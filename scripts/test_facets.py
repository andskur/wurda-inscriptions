# SPDX-License-Identifier: MPL-2.0
"""Unit tests for schemas/facets.schema.json and scripts/build_facets.py."""

from __future__ import annotations

import hashlib
import json
import pathlib
import tempfile
import unittest

import build_facets as bf

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _sample_doc() -> dict[str, object]:
    return {
        "format": 1,
        "regions": ["sweden", "norway", "eastern-europe"],
        "subregions": ["", "Uppland", "Russia"],
        "objects": ["runestones", "sticks"],
        "materials": ["stone", "wood"],
        "entries": {
            "u-1": [0, 1, 0, 0, 5],
            "x-ladoga-1": [2, 2, 1, 1, 0],
        },
    }


class FacetsSchemaAndValidationTests(unittest.TestCase):
    def test_accepts_valid_document(self) -> None:
        self.assertEqual(bf.validate_facets_document(_sample_doc(), REPO_ROOT), [])

    def test_rejects_out_of_bounds_indices(self) -> None:
        doc = _sample_doc()
        entries = dict(doc["entries"])  # type: ignore[arg-type]
        entries["u-2"] = [0, 99, 0, 0, 0]
        doc["entries"] = entries
        errors = bf.validate_facets_document(doc, REPO_ROOT)
        self.assertEqual(len(errors), 1)
        self.assertIn("subregions index 99", errors[0])

    def test_rejects_invalid_flags_and_missing_empty_subregion(self) -> None:
        doc = _sample_doc()
        doc["subregions"] = ["Uppland"]
        self.assertTrue(bf.validate_facets_document(doc, REPO_ROOT))

        doc2 = _sample_doc()
        entries = dict(doc2["entries"])  # type: ignore[arg-type]
        entries["u-1"] = [0, 1, 0, 0, 8]
        doc2["entries"] = entries
        self.assertTrue(bf.validate_facets_document(doc2, REPO_ROOT))

    def test_compare_handles_reordered_dictionaries(self) -> None:
        left = _sample_doc()
        right = {
            "format": 1,
            "regions": ["eastern-europe", "sweden", "norway"],
            "subregions": ["", "Russia", "Uppland"],
            "objects": ["sticks", "runestones"],
            "materials": ["wood", "stone"],
            "entries": {
                "u-1": [1, 2, 1, 1, 5],
                "x-ladoga-1": [0, 1, 0, 0, 0],
            },
        }
        self.assertEqual(bf.compare_facets_documents(left, right), [])

        right["entries"]["u-1"] = [1, 2, 1, 1, 4]  # type: ignore[index]
        diffs = bf.compare_facets_documents(left, right)
        self.assertEqual(len(diffs), 1)
        self.assertIn("u-1", diffs[0])

    def test_write_output_is_compact_and_hashes_match(self) -> None:
        doc = _sample_doc()
        with tempfile.TemporaryDirectory() as tmp:
            out_path, digest, size = bf.write_facets_output(doc, pathlib.Path(tmp))
            raw = out_path.read_bytes()
            self.assertEqual(len(raw), size)
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
            self.assertEqual(json.loads(raw.decode("utf-8")), doc)
            self.assertNotIn(b"\n", raw)
            sha_text = (pathlib.Path(tmp) / "facets.json.sha256").read_text(encoding="utf-8")
            self.assertEqual(sha_text, f"{digest}  facets.json\n")


if __name__ == "__main__":
    unittest.main()
