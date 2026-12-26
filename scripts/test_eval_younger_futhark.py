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
        self.assertIn("haraltR", alts)
        self.assertNotIn("haRaltR", alts)

        main, alts = eyf.write_younger_futhark("ok")
        self.assertEqual(main, "auk")
        self.assertIn("uk", alts)
        self.assertIn("ok", alts)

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

        self.assertEqual(eyf.write_younger_futhark("ǫnd")[0], "ant")
        self.assertEqual(eyf.write_younger_futhark("önd")[0], "ant")
        self.assertIn("at", eyf.write_younger_futhark("ǫnd")[1])
        self.assertIn("ont", eyf.write_younger_futhark("ǫnd")[1])
        self.assertIn("unt", eyf.write_younger_futhark("ǫnd")[1])
        self.assertEqual(eyf.write_younger_futhark("ą")[0], "o")
        self.assertEqual(eyf.write_younger_futhark("x")[0], "ks")
        self.assertEqual(eyf.write_younger_futhark("z")[0], "ts")
        self.assertEqual(eyf.write_younger_futhark("ey")[0], "au")
        self.assertIn("u", eyf.write_younger_futhark("ey")[1])
        # Consecutive vowels do not collapse as consonant geminates, and non-final r stays r.
        main, alts = eyf.write_younger_futhark("vráa")
        self.assertEqual(main, "uraa")
        self.assertNotIn("uRaa", alts)
        main, alts = eyf.write_younger_futhark("armr")
        self.assertEqual(main, "armr")
        self.assertIn("armR", alts)
        self.assertNotIn("aRmR", alts)
        main, alts = eyf.write_younger_futhark("bróðir")
        self.assertEqual(main, "bruþir")
        self.assertIn("bruþiR", alts)
        self.assertNotIn("bRuþiR", alts)
        main, alts = eyf.write_younger_futhark("þriʀ")
        self.assertEqual(main, "þriR")
        self.assertEqual(alts, [])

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

    def test_report_records_engine_prediction_source_and_parity(self) -> None:
        report = eyf.format_report(
            {
                "source": {
                    "database": "TestDB",
                    "version": "1.0",
                    "updated": "2026-01-01",
                    "archive": "test.zip",
                    "sha256": "0" * 64,
                    "licence": "ODbL-1.0",
                    "official_url": "https://example.org",
                },
                "viking_age_records": 1,
                "runtyper_counts": {"kortkvist": 1, "långkvist": 0, "stavlösa": 0},
                "total_tokens": 1,
                "unique_fvn_words": ["konungʀ"],
                "prediction_source": "wurda-alphabet engine (abc1234)",
                "parity_checked_count": 1,
                "parity_mismatches": [],
                "exact_merged": 1,
                "alt_merged": 1,
                "exact_strict": 1,
                "alt_strict": 1,
                "trial_exact_merged": 1,
                "r_runar": {},
                "r_austr": {},
                "init_r": 0,
                "init_R": 0,
                "stein_top": [],
                "top_mismatches": [],
                "golden_inscriptions": [],
            }
        )
        self.assertIn("wurda-alphabet engine (abc1234)", report)
        self.assertIn("0** mismatches", report)


if __name__ == "__main__":
    unittest.main()
