# SPDX-License-Identifier: MPL-2.0
"""Unit tests for Viking Age Rundata import helpers."""

from __future__ import annotations

import json
import pathlib
import unittest

import import_viking_age as imp_v

ROOT = pathlib.Path(__file__).resolve().parent.parent


class ImportVikingTests(unittest.TestCase):
    def test_parse_rune_variants_only_when_explicit(self) -> None:
        self.assertIsNone(imp_v.parse_rune_variants(""))
        self.assertIsNone(imp_v.parse_rune_variants("stuprunor"))
        self.assertEqual(imp_v.parse_rune_variants("kortkvist"), ["short-twig"])
        self.assertEqual(imp_v.parse_rune_variants("långkvist"), ["long-branch"])
        self.assertEqual(imp_v.parse_rune_variants("stavlösa"), ["staveless"])
        self.assertEqual(
            imp_v.parse_rune_variants("långkvist och stavlösa"),
            ["long-branch", "staveless"],
        )

    def test_parse_viking_dating(self) -> None:
        self.assertEqual(imp_v.parse_viking_dating("V 800-t")[0:3], ("viking", 800, 899))
        self.assertEqual(imp_v.parse_viking_dating("U/V 600-800")[0:3], ("proto_norse_and_viking", 600, 800))
        self.assertEqual(
            imp_v.parse_viking_dating("U/V 675-775/800 (Imer 2007)")[0:3],
            ("proto_norse_and_viking", 675, 800),
        )
        self.assertEqual(
            imp_v.parse_viking_dating("U/V 560/570-775/800 (Imer 2007)")[0:3],
            ("proto_norse_and_viking", 560, 800),
        )
        self.assertEqual(imp_v.parse_viking_dating("V/M")[0], "viking_and_medieval")
        self.assertEqual(imp_v.parse_viking_dating("V?")[0], "viking_uncertain")

    def test_parse_viking_sections_mixed_and_variants(self) -> None:
        secs = imp_v.parse_viking_sections(
            "§A=U 375/400-560/570 (Imer 2007), §B=V",
            "§A harija ÷ leugaz §B skanmals",
        )
        self.assertEqual([(s["label"], s["period"]) for s in secs], [("§A", "proto_norse"), ("§B", "viking")])

        vsecs = imp_v.parse_viking_sections("V", "§P stain §Q stin")
        self.assertEqual([(s["label"], s["variant_group"]) for s in vsecs], [("§P", "P"), ("§Q", "Q")])

        ap_secs = imp_v.parse_viking_sections("V", "§AP stain §AQ stin")
        self.assertEqual([(s["label"], s["variant_group"]) for s in ap_secs], [("§AP", "P"), ("§AQ", "Q")])

    def test_strip_fvn_word_proper_name_marker(self) -> None:
        self.assertEqual(imp_v.strip_fvn_word('"Haraldr,'), ("Haraldr", True))
        self.assertEqual(imp_v.strip_fvn_word("konungr"), ("konungr", False))
        self.assertEqual(imp_v.strip_fvn_word("<xyz>"), (None, False))
        self.assertEqual(imp_v.strip_fvn_word("..."), (None, False))

    def test_infer_viking_country(self) -> None:
        self.assertEqual(imp_v.infer_viking_country("U", "Uppland"), "SE")
        self.assertEqual(imp_v.infer_viking_country("N", "Oslo"), "NO")
        self.assertEqual(imp_v.infer_viking_country("DR", "Nørrejylland"), "DK")
        self.assertEqual(imp_v.infer_viking_country("DR", "Skåne"), "SE")
        self.assertEqual(imp_v.infer_viking_country("E", "York"), "GB")
        self.assertEqual(imp_v.infer_viking_country("IM", None), "IM")

    def test_key_stones_in_corpus(self) -> None:
        vdir = ROOT / "inscriptions-viking"
        if not vdir.is_dir():
            self.skipTest("inscriptions-viking not present")
        dr42 = json.loads((vdir / "dr-42.json").read_text(encoding="utf-8"))
        self.assertIsNone(dr42["inscription"]["rune_variant"])
        self.assertTrue(any(t["fvn"] == "Haraldr" and t["is_name"] for t in dr42["tokens"]))
        self.assertTrue(any(t["fvn"] == "konungr" and not t["is_name"] for t in dr42["tokens"]))

        og136 = json.loads((vdir / "og-136.json").read_text(encoding="utf-8"))
        self.assertEqual(og136["inscription"]["rune_variant"], ["short-twig"])

        hs14 = json.loads((vdir / "hs-14.json").read_text(encoding="utf-8"))
        self.assertEqual(hs14["inscription"]["rune_variant"], ["staveless"])

        proto_ids = {p.stem for p in (ROOT / "inscriptions").glob("*.json")}
        viking_ids = {p.stem for p in vdir.glob("*.json")}
        self.assertEqual(sorted(proto_ids & viking_ids), [])
        self.assertTrue({"g-361", "dr-dksj103", "ol-nor2003-26", "so-32"}.issubset(proto_ids))

    def test_dating_precision_bounds(self) -> None:
        self.assertEqual(imp_v.parse_viking_dating("M b 1200-t")[1:3], (1200, 1233))
        self.assertEqual(imp_v.parse_viking_dating("M m 1200-t")[1:3], (1234, 1266))
        self.assertEqual(imp_v.parse_viking_dating("M s 1200-t")[1:3], (1267, 1299))
        self.assertEqual(imp_v.parse_viking_dating("M början av 1200-t")[1:3], (1200, 1233))
        self.assertEqual(imp_v.parse_viking_dating("M mitten av 1100-t")[1:3], (1134, 1166))
        self.assertEqual(imp_v.parse_viking_dating("M slutet av 1300-t")[1:3], (1367, 1399))
        self.assertEqual(imp_v.parse_viking_dating("M första hälften av 1200-t")[1:3], (1200, 1249))
        self.assertEqual(imp_v.parse_viking_dating("M andra hälften av 1200-t")[1:3], (1250, 1299))
        self.assertEqual(imp_v.parse_viking_dating("M s 1100-t - b 1200-t")[1:3], (1167, 1233))
        self.assertEqual(imp_v.parse_viking_dating("M ca 1200")[1:3], (1200, 1200))
        self.assertEqual(imp_v.parse_viking_dating("V omkr. 1000")[1:3], (1000, 1000))
        self.assertEqual(imp_v.parse_viking_dating("M s 1200-t - omkr. 1300")[1:3], (1267, 1300))
        self.assertEqual(imp_v.parse_viking_dating("V ej yngre än mitten av 1000-t")[1:3], (None, None))
        self.assertEqual(imp_v.parse_viking_dating("M mitten av 1200-talet")[1:3], (1234, 1266))
        self.assertEqual(imp_v.parse_viking_dating("M 1300-t")[1:3], (1300, 1399))
        self.assertEqual(imp_v.parse_viking_dating("M 1400-t")[1:3], (1400, 1499))
        self.assertEqual(imp_v.parse_viking_dating("M m 1300-t")[1:3], (1334, 1366))
        self.assertEqual(imp_v.parse_viking_dating("M 1280-t")[1:3], (1280, 1289))
        self.assertEqual(imp_v.parse_viking_dating("V 1030-t")[1:3], (1030, 1039))
        self.assertEqual(imp_v.parse_viking_dating("V b 1070-t")[1:3], (1070, 1073))


if __name__ == "__main__":
    unittest.main()
