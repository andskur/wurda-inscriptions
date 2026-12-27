#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Read and check the inscription photo list in photos/."""

from __future__ import annotations

import collections
import json
import pathlib
import sys
from typing import Any

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent

CORPUS_DIRS = (
    "inscriptions",
    "inscriptions-viking",
    "inscriptions-medieval",
    "inscriptions-gotland",
)

LICENCES: dict[str, tuple[str, str]] = {
    "PDM-1.0": ("Public Domain Mark 1.0", "https://creativecommons.org/publicdomain/mark/1.0/"),
    "PD": ("Public domain", "https://creativecommons.org/publicdomain/mark/1.0/"),
    "CC0-1.0": ("CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/"),
    "CC-BY-2.0": ("CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/"),
    "CC-BY-2.5": ("CC BY 2.5", "https://creativecommons.org/licenses/by/2.5/"),
    "CC-BY-3.0": ("CC BY 3.0", "https://creativecommons.org/licenses/by/3.0/"),
    "CC-BY-4.0": ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"),
    "CC-BY-SA-2.0": ("CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/"),
    "CC-BY-SA-2.5": ("CC BY-SA 2.5", "https://creativecommons.org/licenses/by-sa/2.5/"),
    "CC-BY-SA-3.0": ("CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/"),
    "CC-BY-SA-4.0": ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"),
}

SOURCES: dict[str, tuple[str, tuple[str, ...]]] = {
    "raa": ("Swedish National Heritage Board (Riksantikvarieämbetet)", ("https://pub.raa.se/",)),
    "shm": (
        "Swedish History Museum (Historiska museet)",
        ("https://samlingar.shm.se/", "https://media.samlingar.shm.se/"),
    ),
    "natmus": ("National Museum of Denmark (Nationalmuseet)", ("https://samlinger.natmus.dk/",)),
    "commons": (
        "Wikimedia Commons",
        ("https://commons.wikimedia.org/", "https://upload.wikimedia.org/", "https://thumb.wikimedia.org/"),
    ),
}


def read_jsonl(path: pathlib.Path) -> list[dict[str, Any]]:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{number}: invalid JSON: {exc}") from exc
    return rows


def _schema_errors(root: pathlib.Path, name: str, rows: list[dict[str, Any]], label: str) -> list[str]:
    schema = json.loads((root / "schemas" / name).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    errors = []
    for number, row in enumerate(rows, 1):
        for err in validator.iter_errors(row):
            loc = ".".join(str(p) for p in err.path) or "<root>"
            errors.append(f"{label}:{number}: {loc}: {err.message}")
    return errors


def validate_photos(root: pathlib.Path = ROOT) -> list[str]:
    """Check both lists: shape, order, licences, credits and links to this corpus."""
    photos_path = root / "photos" / "photos.jsonl"
    links_path = root / "photos" / "links.jsonl"
    try:
        photos = read_jsonl(photos_path)
        links = read_jsonl(links_path)
    except (OSError, ValueError) as exc:
        return [str(exc)]

    errors = _schema_errors(root, "photo.schema.json", photos, "photos.jsonl")
    errors += _schema_errors(root, "photo-link.schema.json", links, "links.jsonl")
    if errors:
        return errors

    signa: dict[str, str] = {}
    for folder in CORPUS_DIRS:
        corpus_dir = root / folder
        if not corpus_dir.is_dir():
            continue
        for path in corpus_dir.glob("*.json"):
            record = json.loads(path.read_text(encoding="utf-8"))
            signa[record["id"]] = record["signum"]

    keys = [(row["inscription"], row["order"]) for row in photos]
    if keys != sorted(keys):
        errors.append("photos.jsonl: lines must be sorted by inscription, then order")
    orders = collections.defaultdict(list)
    names: dict[str, str] = {}
    seen_images: set[tuple[str, str]] = set()
    for number, row in enumerate(photos, 1):
        where = f"photos.jsonl:{number}"
        orders[row["inscription"]].append(row["order"])
        if names.setdefault(row["inscription"], row["signum"]) != row["signum"]:
            errors.append(f"{where}: two signa for inscription '{row['inscription']}'")
        image = (row["inscription"], row["source_image"])
        if image in seen_images:
            errors.append(f"{where}: the same image is listed twice for '{row['inscription']}'")
        seen_images.add(image)
        prefixes = SOURCES[row["source"]][1]
        for field in ("source_page", "source_image"):
            if not row[field].startswith(prefixes):
                errors.append(f"{where}: {field} is not a {row['source']} address")
        if row["licence"].startswith("CC-BY") and not (row["creator"] or row["institution"]):
            errors.append(f"{where}: {row['licence']} needs a creator or an institution to credit")
        if row["crop"] is not None and 0 in row["crop"][2:]:
            errors.append(f"{where}: crop is empty")
        if "remote" in row:
            if row["source"] != "commons" or row["source_sha256"] is not None or row["crop"] is not None:
                errors.append(f"{where}: remote is only for whole, uncopied Wikimedia Commons pictures")
        elif row["source_sha256"] is None:
            errors.append(f"{where}: a copied picture needs source_sha256")
        if row["signum"] in row["also_shows"]:
            errors.append(f"{where}: also_shows repeats the photo's own signum")
    for inscription, found in orders.items():
        if sorted(found) != list(range(1, len(found) + 1)):
            errors.append(f"photos.jsonl: '{inscription}': order must run from 1 without gaps")

    link_ids = [row["inscription"] for row in links]
    if link_ids != sorted(set(link_ids)):
        errors.append("links.jsonl: lines must be sorted by inscription, one line each")
    for row in links:
        if row["inscription"] in orders:
            errors.append(f"links.jsonl: '{row['inscription']}' already has an open photo")
        names.setdefault(row["inscription"], row["signum"])

    for inscription, signum in names.items():
        if inscription in signa and signa[inscription] != signum:
            errors.append(f"photos: '{inscription}' is '{signa[inscription]}' in the corpus, not '{signum}'")
    return errors


def main() -> int:
    errors = validate_photos(ROOT)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    photos = read_jsonl(ROOT / "photos" / "photos.jsonl")
    links = read_jsonl(ROOT / "photos" / "links.jsonl")
    covered = len({row["inscription"] for row in photos})
    print(f"Validated {len(photos)} photo(s) of {covered} inscription(s) and {len(links)} link(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
