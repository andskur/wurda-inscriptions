# SPDX-License-Identifier: MPL-2.0
"""Tests covering the Swedish-to-English object and material vocabulary table."""

from __future__ import annotations

import json
import pathlib
import shutil
import tempfile
import unittest

import import_rundata as imp
import validate

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


class VocabularyTests(unittest.TestCase):
    def test_vocabulary_covers_entire_corpus(self) -> None:
        vocab = imp.load_vocabulary(REPO_ROOT / "data" / "vocabulary-sv-en.tsv")
        self.assertTrue(vocab)
        missing: list[tuple[str, str, str]] = []
        for path in sorted((REPO_ROOT / "inscriptions").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            obj = data["object"]
            for category, raw_key, sv_key, en_key in (
                ("object_type", "type", "object_type_sv", "object_type_en"),
                ("material_type", "material_type", "material_type_sv", "material_type_en"),
                ("material", "material", "material_sv", "material_en"),
            ):
                val = obj[raw_key]
                self.assertEqual(obj[sv_key], val, f"{path}: {sv_key}")
                if val is None:
                    self.assertIsNone(obj[en_key], f"{path}: {en_key}")
                else:
                    if (category, val) not in vocab:
                        missing.append((path.name, category, val))
                    else:
                        self.assertEqual(obj[en_key], vocab[(category, val)], f"{path}: {en_key}")
        self.assertEqual(missing, [], f"missing vocabulary entries: {missing}")

    def test_homonym_disambiguation_by_category(self) -> None:
        vocab = imp.load_vocabulary(REPO_ROOT / "data" / "vocabulary-sv-en.tsv")
        self.assertEqual(vocab[("object_type", "ask")], "box")
        self.assertEqual(vocab[("material", "ask")], "ash")

    def test_missing_vocabulary_entry_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dst = pathlib.Path(tmp)
            shutil.copytree(REPO_ROOT / "schemas", dst / "schemas")
            shutil.copytree(REPO_ROOT / "config", dst / "config")
            shutil.copy(REPO_ROOT / "reviewers.yaml", dst / "reviewers.yaml")
            (dst / "data").mkdir(parents=True, exist_ok=True)
            vocab_lines = (REPO_ROOT / "data" / "vocabulary-sv-en.tsv").read_text(encoding="utf-8").splitlines()
            filtered = [line for line in vocab_lines if line != "object_type\tkam\tcomb"]
            (dst / "data" / "vocabulary-sv-en.tsv").write_text("\n".join(filtered) + "\n", encoding="utf-8")
            (dst / "inscriptions").mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO_ROOT / "inscriptions" / "dr-207.json", dst / "inscriptions" / "dr-207.json")
            errs = validate.validate_repo(dst)
            self.assertTrue(any("missing from data/vocabulary-sv-en.tsv" in e for e in errs), errs)

    def test_duplicate_vocabulary_entry_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "vocab.tsv"
            p.write_text("category\tsv\ten\nobject_type\tkam\tcomb\nobject_type\tkam\tcomb2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                imp.load_vocabulary(p)


if __name__ == "__main__":
    unittest.main()
