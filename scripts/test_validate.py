# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/validate.py."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import validate

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _copy_minimal_repo(dst: pathlib.Path) -> pathlib.Path:
    shutil.copytree(REPO_ROOT / "schemas", dst / "schemas")
    shutil.copytree(REPO_ROOT / "config", dst / "config")
    shutil.copytree(REPO_ROOT / "data", dst / "data")
    shutil.copy(REPO_ROOT / "reviewers.yaml", dst / "reviewers.yaml")
    (dst / "inscriptions").mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO_ROOT / "inscriptions" / "dr-207.json", dst / "inscriptions" / "dr-207.json")
    return dst


class ValidateTests(unittest.TestCase):
    def test_repo_validates(self) -> None:
        self.assertEqual(validate.validate_repo(REPO_ROOT), [])

    def test_bad_span_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_minimal_repo(pathlib.Path(tmp))
            p = root / "inscriptions" / "dr-207.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["tokens"][0]["span"]["end"] -= 1
            p.write_text(json.dumps(data), encoding="utf-8")
            errs = validate.validate_repo(root)
            self.assertTrue(any("span slice" in e for e in errs), errs)

    def test_proposed_link_cannot_be_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_minimal_repo(pathlib.Path(tmp))
            p = root / "inscriptions" / "dr-207.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["tokens"][0]["unlinked_reason"] = None
            data["tokens"][0]["links"] = [
                {
                    "entry": "gem-pro/harjaz-1",
                    "kind": "direct",
                    "basis": "analyser",
                    "status": "accepted",
                    "matched_form": "harja",
                    "sources": [
                        {
                            "kind": "rundata",
                            "database": "Rundata 3.1",
                            "file": "RUNTEXT",
                            "signum": "DR 207 U",
                        }
                    ],
                }
            ]
            p.write_text(json.dumps(data), encoding="utf-8")
            errs = validate.validate_repo(root)
            self.assertTrue(errs, "expected schema error for accepted analyser link")

    def test_unknown_reviewer_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_minimal_repo(pathlib.Path(tmp))
            p = root / "inscriptions" / "dr-207.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["tokens"][0]["unlinked_reason"] = None
            data["tokens"][0]["links"] = [
                {
                    "entry": "gem-pro/harjaz-1",
                    "kind": "direct",
                    "basis": "reviewed",
                    "status": "accepted",
                    "matched_form": "harja",
                    "by": "nobody",
                    "date": "2026-12-19",
                    "sources": [
                        {
                            "kind": "rundata",
                            "database": "Rundata 3.1",
                            "file": "RUNTEXT",
                            "signum": "DR 207 U",
                        }
                    ],
                }
            ]
            p.write_text(json.dumps(data), encoding="utf-8")
            errs = validate.validate_repo(root)
            self.assertTrue(any("unknown reviewer" in e for e in errs), errs)

    def test_empty_reviewers_file_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_minimal_repo(pathlib.Path(tmp))
            (root / "reviewers.yaml").write_text("reviewers: {}\n", encoding="utf-8")
            self.assertEqual(validate.validate_repo(root), [])

    def test_non_reviewed_cannot_carry_by_or_date(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _copy_minimal_repo(pathlib.Path(tmp))
            p = root / "inscriptions" / "dr-207.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            tok = copy.deepcopy(data["tokens"][0])
            tok["unlinked_reason"] = None
            tok["links"] = [
                {
                    "entry": "gem-pro/harjaz-1",
                    "kind": "direct",
                    "basis": "sources_agree",
                    "status": "accepted",
                    "matched_form": "harja",
                    "by": "reviewer1",
                    "date": "2026-12-19",
                    "sources": [
                        {
                            "kind": "rundata",
                            "database": "Rundata 3.1",
                            "file": "RUNTEXT",
                            "signum": "DR 207 U",
                        }
                    ],
                }
            ]
            data["tokens"][0] = tok
            p.write_text(json.dumps(data), encoding="utf-8")
            errs = validate.validate_repo(root)
            self.assertTrue(errs, "expected schema error for by/date on sources_agree")


if __name__ == "__main__":
    unittest.main()
