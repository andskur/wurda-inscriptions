#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Unit tests for eval_younger_futhark.py (no external archive required)."""

from __future__ import annotations

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import eval_younger_futhark as eyf  # noqa: E402


class EvalYoungerFutharkTests(unittest.TestCase):
    def test_core_words_and_alternatives(self) -> None:
        main, alts = eyf.write_younger_futhark("konungʀ")
        self.assertEqual(main, "kunukR")
        self.assertIn("kununkR", alts)
        self.assertIn("konukR", alts)

        main, alts = eyf.write_younger_futhark("Haraldr")
        self.assertEqual(main, "haraltr")
        self.assertIn("haRaltR", alts)

        main, _ = eyf.write_younger_futhark("þegn")
        self.assertEqual(main, "þikn")

        main, _ = eyf.write_younger_futhark("skip")
        self.assertEqual(main, "skib")

        main, alts = eyf.write_younger_futhark("steinn")
        self.assertEqual(main, "stain")
        self.assertIn("stin", alts)

    def test_r_vs_yr_and_special_letters(self) -> None:
        main, alts = eyf.write_younger_futhark("rúnar")
        self.assertEqual(main, "runar")
        self.assertIn("runaR", alts)

        main, alts = eyf.write_younger_futhark("rúnaʀ")
        self.assertEqual(main, "runaR")
        self.assertNotIn("RunaR", alts)

        self.assertEqual(eyf.write_younger_futhark("ǫnd")[0], "unt")
        self.assertEqual(eyf.write_younger_futhark("önd")[0], "unt")
        self.assertIn("ut", eyf.write_younger_futhark("ǫnd")[1])
        self.assertEqual(eyf.write_younger_futhark("ą")[0], "o")
        self.assertEqual(eyf.write_younger_futhark("x")[0], "ks")
        self.assertEqual(eyf.write_younger_futhark("z")[0], "ts")
        self.assertEqual(eyf.write_younger_futhark("ey")[0], "au")
        self.assertIn("u", eyf.write_younger_futhark("ey")[1])

    def test_token_cleaning_and_sha_check(self) -> None:
        self.assertEqual(
            eyf.clean_tokens("§A : haraltr : kunukR ¶ baþ"),
            ["haraltr", "kunukR", "baþ"],
        )
        ok, norm = eyf.is_clearly_read_pair("faþur", "fôður")
        self.assertTrue(ok)
        self.assertEqual(norm, "fǫður")
        self.assertFalse(eyf.is_clearly_read_pair("st(a)in", "stein")[0])
        self.assertFalse(eyf.is_clearly_read_pair("stain", "stein/steinn")[0])

        with tempfile.TemporaryDirectory() as tmp:
            bad = pathlib.Path(tmp) / "bad.zip"
            bad.write_bytes(b"not-a-valid-archive")
            with self.assertRaises(ValueError):
                eyf.evaluate_archive(bad, {"sha256": "0" * 64})


if __name__ == "__main__":
    unittest.main()
