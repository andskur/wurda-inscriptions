# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/photos.py and scripts/build_photos.py."""

from __future__ import annotations

import hashlib
import io
import json
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

import build_photos
from PIL import Image

import photos

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _picture(width: int = 60, height: int = 40, orientation: int | None = None) -> bytes:
    image = Image.new("RGB", (width, height), (200, 30, 30))
    image.paste((30, 30, 200), (width // 2, 0, width, height))
    out = io.BytesIO()
    exif = Image.Exif()
    if orientation is not None:
        exif[0x0112] = orientation
    image.save(out, "PNG", exif=exif)
    return out.getvalue()


def _photo(data: bytes, **changes: object) -> dict[str, object]:
    row: dict[str, object] = {
        "inscription": "dr-207",
        "signum": "DR 207",
        "order": 1,
        "kind": "photo",
        "caption": "Comb",
        "creator": "A. Photographer",
        "institution": "Nationalmuseet",
        "licence": "CC-BY-SA-4.0",
        "source": "natmus",
        "source_page": "https://samlinger.natmus.dk/do/asset/1",
        "source_image": "https://samlinger.natmus.dk/do/asset/1.jpg",
        "source_sha256": hashlib.sha256(data).hexdigest(),
        "crop": None,
        "also_shows": [],
        "matched_by": "museum_number",
    }
    row.update(changes)
    return row


def _remote(**changes: object) -> dict[str, object]:
    row = _photo(
        b"",
        source="commons",
        source_page="https://commons.wikimedia.org/wiki/File:Comb.jpg",
        source_image="https://upload.wikimedia.org/wikipedia/commons/a/ab/Comb.jpg",
        source_sha256=None,
        remote={
            "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Comb.jpg/960px-Comb.jpg",
            "width": 960,
            "height": 640,
        },
    )
    row.update(changes)
    return row


class PhotoCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(REPO_ROOT / "schemas", self.root / "schemas")
        (self.root / "inscriptions").mkdir()
        shutil.copy(REPO_ROOT / "inscriptions" / "dr-207.json", self.root / "inscriptions")
        (self.root / "photos").mkdir()
        self.data = _picture()

    def write(self, rows: list[dict[str, object]], links: list[dict[str, object]] | None = None) -> None:
        for name, items in (("photos.jsonl", rows), ("links.jsonl", links or [])):
            text = "".join(json.dumps(item) + "\n" for item in items)
            (self.root / "photos" / name).write_text(text, encoding="utf-8")

    def errors(self, *rows: dict[str, object], links: list[dict[str, object]] | None = None) -> str:
        self.write(list(rows), links)
        return "\n".join(photos.validate_photos(self.root))


class ValidateTests(PhotoCase):
    def test_repo_list_is_valid(self) -> None:
        self.assertEqual(photos.validate_photos(REPO_ROOT), [])

    def test_good_row_passes(self) -> None:
        self.assertEqual(self.errors(_photo(self.data)), "")

    def test_closed_licence_is_refused(self) -> None:
        self.assertIn("licence", self.errors(_photo(self.data, licence="CC-BY-NC-4.0")))

    def test_cc_by_needs_a_credit(self) -> None:
        self.assertIn("needs a creator", self.errors(_photo(self.data, creator=None, institution=None)))

    def test_wrong_signum_is_refused(self) -> None:
        self.assertIn("in the corpus", self.errors(_photo(self.data, signum="DR 208")))

    def test_signa_are_checked_across_all_corpora(self) -> None:
        for folder, ins_id, signum, wrong in (
            ("inscriptions-viking", "dr-42", "DR 42", "DR 43"),
            ("inscriptions-medieval", "n-216", "N 216", "N 217"),
            ("inscriptions-gotland", "g-1", "G 1", "G 2"),
        ):
            corpus_dir = self.root / folder
            corpus_dir.mkdir(exist_ok=True)
            (corpus_dir / f"{ins_id}.json").write_text(
                json.dumps({"id": ins_id, "signum": signum}),
                encoding="utf-8",
            )
            with self.subTest(folder=folder):
                self.assertEqual(self.errors(_photo(self.data, inscription=ins_id, signum=signum)), "")
                self.assertIn("in the corpus", self.errors(_photo(self.data, inscription=ins_id, signum=wrong)))
                link = {"inscription": ins_id, "signum": wrong, "label": "RuneS", "url": "https://example.org/"}
                self.assertIn("in the corpus", self.errors(links=[link]))

    def test_source_address_must_match_source(self) -> None:
        self.assertIn("not a raa address", self.errors(_photo(self.data, source="raa")))

    def test_uncopied_picture_must_come_from_wikimedia(self) -> None:
        self.assertEqual(self.errors(_remote()), "")
        self.assertIn("uncopied Wikimedia", self.errors(_remote(crop=[0, 0, 5, 5])))
        self.assertIn("needs source_sha256", self.errors(_photo(self.data, source_sha256=None)))
        elsewhere = {"url": "https://example.org/x.jpg", "width": 9, "height": 9}
        self.assertIn("does not match", self.errors(_remote(remote=elsewhere)))

    def test_order_has_no_gaps(self) -> None:
        self.assertIn("without gaps", self.errors(_photo(self.data, order=2)))

    def test_link_and_photo_exclude_each_other(self) -> None:
        link = {"inscription": "dr-207", "signum": "DR 207", "label": "RuneS", "url": "https://example.org/"}
        self.assertIn("already has an open photo", self.errors(_photo(self.data), links=[link]))


class BuildTests(PhotoCase):
    def build(self, *rows: dict[str, object], links: list[dict[str, object]] | None = None) -> tuple[pathlib.Path, dict]:
        self.write(list(rows), links)
        cache = self.root / "cache"
        cache.mkdir()
        for row in rows:
            (cache / build_photos.cache_name(str(row["source_image"]))).write_bytes(self.data)
        out = self.root / "out"
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("no network in tests")):
            index = build_photos.build(self.root, out, cache, "2026.12.25-1", 1)
        return out, index

    def test_index_carries_credit_and_link(self) -> None:
        link = {"inscription": "sg-1", "signum": "SG-1", "label": "RuneS", "url": "https://example.org/"}
        out, index = self.build(_photo(self.data), links=[link])
        photo = index["inscriptions"]["dr-207"]["photos"][0]
        self.assertEqual(photo["licence"], "CC BY-SA 4.0")
        self.assertEqual(photo["changes"], "resized")
        self.assertEqual((photo["width"], photo["height"]), (60, 40))
        self.assertEqual(index["inscriptions"]["sg-1"]["link"]["url"], "https://example.org/")
        self.assertEqual(json.loads((out / "photos.json").read_text(encoding="utf-8")), index)
        self.assertIn("A. Photographer, Nationalmuseet", (out / "CREDITS.md").read_text(encoding="utf-8"))
        self.assertIn("dr-207-1.webp", (out / "SHA256SUMS").read_text(encoding="utf-8"))

    def test_uncopied_picture_is_only_listed(self) -> None:
        self.write([_remote()])
        out = self.root / "out"
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("no network in tests")):
            index = build_photos.build(self.root, out, self.root / "cache", "2026.12.25-1", 1)
        photo = index["inscriptions"]["dr-207"]["photos"][0]
        self.assertIsNone(photo["file"])
        self.assertTrue(photo["remote_url"].endswith("/960px-Comb.jpg"))
        self.assertEqual(photo["changes"], "resized")
        self.assertEqual(list(out.rglob("*.webp")), [])
        self.assertIsNone(index["inscriptions"]["dr-207"]["thumb"])
        self.assertIn("loaded from Wikimedia", (out / "CREDITS.md").read_text(encoding="utf-8"))

    def test_list_picture_is_a_small_square_of_the_first_photo(self) -> None:
        link = {"inscription": "sg-1", "signum": "SG-1", "label": "RuneS", "url": "https://example.org/"}
        second = "https://samlinger.natmus.dk/do/asset/2.jpg"
        rows = [
            _photo(self.data, crop=[0, 0, 30, 40]),
            _photo(self.data, order=2, source_image=second, crop=[30, 0, 30, 40]),
        ]
        out, index = self.build(*rows, links=[link])
        thumb = index["inscriptions"]["dr-207"]["thumb"]
        self.assertEqual(thumb["file"], "thumbs/dr-207.webp")
        data = (out / thumb["file"]).read_bytes()
        self.assertEqual((thumb["bytes"], thumb["sha256"]), (len(data), hashlib.sha256(data).hexdigest()))
        with Image.open(io.BytesIO(data)) as image:
            self.assertEqual(image.size, (160, 160))
            red, _, blue = image.convert("RGB").getpixel((80, 80))
        self.assertGreater(red, blue)
        self.assertIsNone(index["inscriptions"]["sg-1"]["thumb"])
        self.assertIn(f"{thumb['sha256']}  thumbs/dr-207.webp", (out / "SHA256SUMS").read_text(encoding="utf-8"))

    def test_crop_is_applied(self) -> None:
        out, index = self.build(_photo(self.data, crop=[30, 0, 30, 40]))
        photo = index["inscriptions"]["dr-207"]["photos"][0]
        self.assertEqual((photo["width"], photo["height"], photo["changes"]), (30, 40, "cropped and resized"))
        with Image.open(out / photo["file"]) as image:
            red, _, blue = image.convert("RGB").getpixel((15, 20))
        self.assertGreater(blue, red)

    def test_transparent_parts_become_white(self) -> None:
        raw = io.BytesIO()
        Image.new("RGBA", (60, 40), (0, 0, 0, 0)).save(raw, "PNG")
        self.data = raw.getvalue()
        out, index = self.build(_photo(self.data))
        with Image.open(out / index["inscriptions"]["dr-207"]["photos"][0]["file"]) as image:
            self.assertGreater(min(image.convert("RGB").getpixel((30, 20))), 250)

    def test_copied_wikimedia_thumbnail_is_valid(self) -> None:
        thumb = _remote()["remote"]["url"]  # type: ignore[index]
        row = _photo(self.data, source="commons", source_page=_remote()["source_page"], source_image=thumb)
        self.assertEqual(self.errors(row), "")

    def test_crop_outside_the_image_fails(self) -> None:
        with self.assertRaisesRegex(ValueError, "outside"):
            self.build(_photo(self.data, crop=[30, 0, 31, 40]))

    def test_rotation_from_the_camera_is_applied(self) -> None:
        self.data = _picture(orientation=6)
        _, index = self.build(_photo(self.data))
        photo = index["inscriptions"]["dr-207"]["photos"][0]
        self.assertEqual((photo["width"], photo["height"]), (40, 60))

    def test_changed_source_image_fails(self) -> None:
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.build(_photo(self.data, source_sha256="0" * 64))


if __name__ == "__main__":
    unittest.main()
