#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Build the inscription photo collection from photos/photos.jsonl.

Downloads each source image once into a cache folder, checks its SHA-256,
applies the listed crop, resizes it and writes a WebP file. The output folder
gets the images, the index `photos.json` that the apps read, `CREDITS.md` and
`SHA256SUMS`. The folder `thumbs` holds one small square picture per inscription
for lists. Needs Pillow; see photos/README.md.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import io
import json
import pathlib
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from PIL import Image, ImageCms, ImageOps

import photos as plist

FORMAT_VERSION = 1
USER_AGENT = "inscription-photo-collector/0.2 (https://wurda.net)"
# Wikimedia asks automated visitors to go slowly: one picture at a time, with a pause.
WIKIMEDIA_PAUSE = 15
_wikimedia = threading.Lock()
MAX_SIDE = 1000
WEBP_QUALITY = 75
# A list row shows the picture at up to 66 points, so this is sharp on most screens.
THUMB_FOLDER = "thumbs"
THUMB_SIDE = 160
THUMB_QUALITY = 70
VERSION_RE = re.compile(r"^\d{4}\.\d{2}\.\d{2}-\d+$")
Image.MAX_IMAGE_PIXELS = 400_000_000


def cache_name(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def fetch(url: str, cache: pathlib.Path, attempts: int = 5) -> bytes:
    """Return the bytes of `url`, from the cache when they are there."""
    path = cache / cache_name(url)
    if path.is_file():
        return path.read_bytes()
    if urllib.parse.urlsplit(url).hostname in ("upload.wikimedia.org", "thumb.wikimedia.org"):
        with _wikimedia:
            data = _download(url, path, attempts)
            time.sleep(WIKIMEDIA_PAUSE)
            return data
    return _download(url, path, attempts)


def _download(url: str, path: pathlib.Path, attempts: int) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = response.read()
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == attempts:
                raise
            retry_after = exc.headers.get("Retry-After", "")
            asked = int(retry_after) + 1 if retry_after.isdigit() else 0
            time.sleep(max(asked, 10 * attempt))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == attempts:
                raise
            time.sleep(10 * attempt)
    tmp = path.with_suffix(".part")
    tmp.write_bytes(data)
    tmp.replace(path)
    return data


def on_white(image: Image.Image) -> Image.Image:
    """Put a picture with transparent parts on white, so that they don't turn black."""
    if not image.has_transparency_data:
        return image
    layer = image.convert("RGBA")
    white = Image.new("RGBA", layer.size, "white")
    return Image.alpha_composite(white, layer).convert("RGB")


def to_srgb(image: Image.Image) -> Image.Image:
    profile = image.info.get("icc_profile")
    if profile and image.mode in ("RGB", "L", "CMYK"):
        try:
            source = ImageCms.ImageCmsProfile(io.BytesIO(profile))
            return ImageCms.profileToProfile(
                image, source, ImageCms.createProfile("sRGB"), outputMode="RGB"
            )
        except ImageCms.PyCMSError:
            pass
    return image.convert("RGB")


def render(data: bytes, crop: list[int] | None) -> tuple[bytes, int, int]:
    """Return WebP bytes, width and height of the finished picture."""
    with Image.open(io.BytesIO(data)) as opened:
        image = ImageOps.exif_transpose(opened)
        if crop is not None:
            left, top, width, height = crop
            if left + width > image.width or top + height > image.height:
                raise ValueError(f"crop {crop} is outside the {image.width} x {image.height} image")
            image = image.crop((left, top, left + width, top + height))
        image = to_srgb(on_white(image))
    image.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    image.save(out, "WEBP", quality=WEBP_QUALITY, method=6)
    return out.getvalue(), image.width, image.height


def render_thumb(picture: bytes) -> bytes:
    """Return a small square WebP with the middle of a finished picture."""
    with Image.open(io.BytesIO(picture)) as opened:
        image = ImageOps.fit(
            opened.convert("RGB"), (THUMB_SIDE, THUMB_SIDE), Image.Resampling.LANCZOS
        )
    out = io.BytesIO()
    image.save(out, "WEBP", quality=THUMB_QUALITY, method=6)
    return out.getvalue()


def make_thumb(entry_id: str, photos: list[dict[str, Any]], out: pathlib.Path) -> dict[str, Any] | None:
    """Write the list picture of one inscription, made from its first copied photo."""
    first = next((photo["file"] for photo in photos if photo["file"]), None)
    if first is None:
        return None
    thumb = render_thumb((out / first).read_bytes())
    name = f"{THUMB_FOLDER}/{entry_id}.webp"
    (out / name).write_bytes(thumb)
    return {"file": name, "bytes": len(thumb), "sha256": hashlib.sha256(thumb).hexdigest()}


def changes(row: dict[str, Any]) -> str:
    """Say what was changed; the CC BY licences ask for this."""
    if "remote" in row:
        return "unchanged" if row["remote"]["url"] == row["source_image"] else "resized"
    return "cropped and resized" if row["crop"] is not None else "resized"


def make_picture(row: dict[str, Any], cache: pathlib.Path, out: pathlib.Path) -> dict[str, Any]:
    """Write the picture file and describe it, or point to Wikimedia's own copy."""
    if "remote" in row:
        remote = row["remote"]
        return {
            "file": None,
            "remote_url": remote["url"],
            "width": remote["width"],
            "height": remote["height"],
            "bytes": 0,
            "sha256": None,
        }
    data = fetch(row["source_image"], cache)
    digest = hashlib.sha256(data).hexdigest()
    if digest != row["source_sha256"]:
        raise ValueError(f"{row['source_image']}: SHA-256 is {digest}, not {row['source_sha256']}")
    picture, width, height = render(data, row["crop"])
    name = f"{row['inscription']}-{row['order']}.webp"
    (out / name).write_bytes(picture)
    return {
        "file": name,
        "remote_url": None,
        "width": width,
        "height": height,
        "bytes": len(picture),
        "sha256": hashlib.sha256(picture).hexdigest(),
    }


def build_one(row: dict[str, Any], cache: pathlib.Path, out: pathlib.Path) -> dict[str, Any]:
    licence_name, licence_url = plist.LICENCES[row["licence"]]
    return {
        **make_picture(row, cache, out),
        "kind": row["kind"],
        "caption": row["caption"],
        "creator": row["creator"],
        "institution": row["institution"],
        "licence": licence_name,
        "licence_url": licence_url,
        "source_name": plist.SOURCES[row["source"]][0],
        "source_url": row["source_page"],
        "changes": changes(row),
        "also_shows": row["also_shows"],
    }


def credits_text(index: dict[str, Any]) -> str:
    lines = [
        "# Photo credits",
        "",
        "Every picture keeps the licence of its source. The pictures were resized, and some were",
        "cropped, as noted on each line. The small pictures in `thumbs` show the middle of the first",
        "photo of an inscription and keep its credit and licence. No picture is covered by the licence of the inscription data.",
        "",
    ]
    for entry in index["inscriptions"].values():
        for photo in entry["photos"]:
            who = ", ".join(x for x in (photo["creator"], photo["institution"]) if x) or "Unknown"
            name = f"`{photo['file']}`" if photo["file"] else "loaded from Wikimedia"
            lines.append(
                f"- {entry['signum']}, {name}: {who}. "
                f"[{photo['licence']}]({photo['licence_url']}), {photo['changes']}. {photo['source_url']}"
            )
    return "\n".join(lines) + "\n"


def build(root: pathlib.Path, out: pathlib.Path, cache: pathlib.Path, version: str, jobs: int) -> dict[str, Any]:
    if not VERSION_RE.match(version):
        raise ValueError(f"version {version!r} must look like 2026.12.25-1")
    errors = plist.validate_photos(root)
    if errors:
        raise ValueError("the photo list is not valid:\n" + "\n".join(errors))
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"{out} is not empty")
    out.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    rows = plist.read_jsonl(root / "photos" / "photos.jsonl")
    links = plist.read_jsonl(root / "photos" / "links.jsonl")

    inscriptions: dict[str, Any] = {}
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for row, photo in zip(rows, pool.map(lambda r: build_one(r, cache, out), rows)):
            entry = inscriptions.setdefault(
                row["inscription"], {"signum": row["signum"], "photos": [], "thumb": None, "link": None}
            )
            entry["photos"].append(photo)
        (out / THUMB_FOLDER).mkdir()
        thumbs = pool.map(lambda item: make_thumb(item[0], item[1]["photos"], out), inscriptions.items())
        for entry, thumb in zip(list(inscriptions.values()), thumbs):
            entry["thumb"] = thumb
    for row in links:
        inscriptions[row["inscription"]] = {
            "signum": row["signum"],
            "photos": [],
            "thumb": None,
            "link": {"label": row["label"], "url": row["url"]},
        }
    index = {
        "format_version": FORMAT_VERSION,
        "version": version,
        "counts": {
            "photos": len(rows),
            "inscriptions_with_photos": len({row["inscription"] for row in rows}),
            "links": len(links),
        },
        "inscriptions": dict(sorted(inscriptions.items())),
    }
    (out / "photos.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (out / "CREDITS.md").write_text(credits_text(index), encoding="utf-8")
    sums = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(out).as_posix()}"
        for path in sorted(out.rglob("*"))
        if path.is_file()
    ]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    return index


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=pathlib.Path, required=True, help="new or empty output folder")
    parser.add_argument("--cache", type=pathlib.Path, required=True, help="folder for source images")
    parser.add_argument("--version", required=True, help="for example 2026.12.25-1")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    try:
        index = build(plist.ROOT, args.out, args.cache, args.version, args.jobs)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    total = sum(p["bytes"] for e in index["inscriptions"].values() for p in e["photos"])
    remote = sum(p["file"] is None for e in index["inscriptions"].values() for p in e["photos"])
    copied = index["counts"]["photos"] - remote
    thumbs = [e["thumb"]["bytes"] for e in index["inscriptions"].values() if e["thumb"]]
    print(f"Wrote {copied} photo(s), {total / 1e6:.1f} MB, to {args.out}; {remote} more load from Wikimedia")
    print(f"Wrote {len(thumbs)} list picture(s), {sum(thumbs) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
