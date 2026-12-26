#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/import_medieval.py."""

from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import import_medieval as imp_m


class ImportMedievalTests(unittest.TestCase):
    def test_strip_semicolon_repeat(self) -> None:
        self.assertEqual(
            imp_m.strip_semicolon_repeat("85;422A M as(s)ir", "DR EM85;422A M"),
            "as(s)ir",
        )
        self.assertEqual(
            imp_m.strip_semicolon_repeat("fanabælti iok biacku þina", "N B184 M"),
            "fanabælti iok biacku þina",
        )

    def test_parse_dating(self) -> None:
        self.assertEqual(imp_m.parse_dating("?"), ("undated", None, None, None))
        p, yf, yt, _ = imp_m.parse_dating("M 1200-1250")
        self.assertEqual((p, yf, yt), ("medieval", 1200, 1250))
        p2, _, _, _ = imp_m.parse_dating("M?")
        self.assertEqual(p2, "medieval_uncertain")

    def test_multiword_latin_braces_mark_every_token_latin_script(self) -> None:
        tx = "+ {HER ÷ HVILIR · BRYNILDR} ÷ biarni"
        fvn = '"Brynildr "Bjarni'
        toks = imp_m.tokenise_medieval(tx, fvn, "non")
        reasons = {t["raw"]: t["unlinked_reason"] for t in toks}
        self.assertEqual(reasons["{HER"], "latin_script")
        self.assertEqual(reasons["HVILIR"], "latin_script")
        self.assertEqual(reasons["BRYNILDR}"], "latin_script")
        self.assertNotEqual(reasons["biarni"], "latin_script")

    def test_latin_and_mixed_classification(self) -> None:
        self.assertEqual(
            imp_m.classify_language(
                "",
                "+ aue maria gratia plena dominus tekum amen",
                "Ave Maria, gratia plena, Dominus tecum. Amen.",
                "Hail Mary, full of grace, the Lord is with you. Amen.",
            ),
            "latin",
        )
        self.assertEqual(
            imp_m.classify_language(
                "",
                "magister iakobus me fecit ok toke køptæ mik",
                'Meistari "Iacobus me fecit ok "Tóki keypti mik.',
                "Master Iacobus made me and Tóki bought me.",
            ),
            "mixed",
        )
        self.assertEqual(
            imp_m.classify_language(
                "",
                "fanabælti iok biacku þina",
                "Fanabelti jók bjarzku þina",
                "May the belt from Fana increase your beauty.",
            ),
            "non",
        )

    def test_latin_inscription_marks_all_tokens_latin_text(self) -> None:
        toks = imp_m.tokenise_medieval("aue maria amen", "Ave Maria amen", "latin")
        self.assertTrue(toks)
        self.assertTrue(all(t["unlinked_reason"] == "latin_text" and not t["links"] for t in toks))

    def test_futhark_tokens_marked(self) -> None:
        toks = imp_m.tokenise_medieval("fuþorkhniastbmlR ion", "<fuþorkhniastbmlR> Jón", "non")
        reasons = {t["raw"]: t["unlinked_reason"] for t in toks}
        self.assertEqual(reasons["fuþorkhniastbmlR"], "futhark_row")
        self.assertNotEqual(reasons["ion"], "futhark_row")

    def test_rune_variant_only_when_named(self) -> None:
        self.assertIsNone(imp_m.parse_medieval_rune_variants(""))
        self.assertIsNone(imp_m.parse_medieval_rune_variants("norska"))
        self.assertEqual(imp_m.parse_medieval_rune_variants("kortkvist"), ["short-twig"])
        self.assertEqual(imp_m.parse_medieval_rune_variants("stavlösa"), ["staveless"])
        self.assertEqual(imp_m.parse_medieval_rune_variants("medeltida runor"), ["medieval"])


if __name__ == "__main__":
    unittest.main()
