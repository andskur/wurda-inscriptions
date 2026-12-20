# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/import_rundata.py."""

from __future__ import annotations

import unittest

import import_rundata as imp


class ImportHelpersTests(unittest.TestCase):
    def test_slugify_signum(self) -> None:
        self.assertEqual(imp.slugify_signum("DR 207"), "dr-207")
        self.assertEqual(imp.slugify_signum("Sö 32"), "so-32")
        self.assertEqual(imp.slugify_signum("DR IK98"), "dr-ik98")
        self.assertEqual(imp.slugify_signum("Bo KJ73"), "bo-kj73")

    def test_split_signum_and_flags(self) -> None:
        self.assertEqual(imp.split_signum_and_flags("DR 207 U"), ("DR 207", False))
        self.assertEqual(imp.split_signum_and_flags("DR 12 †U"), ("DR 12", True))
        self.assertEqual(imp.split_signum_and_flags("Sö 32 $U/V"), ("Sö 32", False))

    def test_infer_country(self) -> None:
        self.assertEqual(imp.infer_country("N", "Rogaland"), "NO")
        self.assertEqual(imp.infer_country("G", "Burs ting"), "SE")
        self.assertEqual(imp.infer_country("DR", "Odense hd, Fyn"), "DK")
        self.assertEqual(imp.infer_country("DR", "Blekinge"), "SE")
        self.assertEqual(imp.infer_country("DR", "Sydslesvig"), "DE")
        self.assertIsNone(imp.infer_country("DR", "?"))

    def test_parse_dating_and_basis(self) -> None:
        self.assertEqual(
            imp.parse_dating("U ca 160 (Imer 2007)"),
            ("proto_norse", 160, 160, "Imer 2007"),
        )
        self.assertEqual(
            imp.parse_dating("U 375/400-460/470 (Imer 2007)"),
            ("proto_norse", 375, 470, "Imer 2007"),
        )
        self.assertEqual(
            imp.parse_dating("U 520/530-560/570 (Imer 2007) ; U 550-700 (Fv 2011)"),
            ("proto_norse", 520, 570, "Imer 2007; Fv 2011"),
        )
        self.assertEqual(
            imp.parse_dating("U 500-t"),
            ("proto_norse", 500, 599, None),
        )
        self.assertEqual(
            imp.parse_dating("U s 400-t - b 500-t"),
            ("proto_norse", 400, 599, None),
        )
        self.assertEqual(
            imp.parse_dating("U 400-500-t"),
            ("proto_norse", 400, 599, None),
        )
        self.assertEqual(
            imp.parse_dating("U ca 650 - ca 700"),
            ("proto_norse", 650, 700, None),
        )
        self.assertEqual(
            imp.parse_dating("U 400-t, något yngre än G 204"),
            ("proto_norse", 400, 499, None),
        )
        self.assertEqual(
            imp.parse_dating("U? (oviss datering)"),
            ("proto_norse_uncertain", None, None, None),
        )
        self.assertEqual(
            imp.parse_dating("U ej äldre än m 500-t"),
            ("proto_norse", None, None, None),
        )
        self.assertEqual(
            imp.parse_dating("§A=U 375/400-560/570 (Imer 2007), §B=V"),
            ("proto_norse_and_viking", 375, 570, "Imer 2007"),
        )

    def test_parse_sections_and_tokenise_mixed(self) -> None:
        tx = "§A harija ÷ leugaz §B skanmals auk"
        per = "§A=U 375/400-560/570 (Imer 2007), §B=V"
        secs = imp.parse_sections(per, tx)
        self.assertEqual([s["label"] for s in secs], ["§A", "§B"])
        self.assertEqual([s["period"] for s in secs], ["proto_norse", "viking"])
        for s in secs:
            for line in s["lines"]:
                self.assertIsNone(line["runes"])
                self.assertIsNone(line["direction"])
                self.assertIsNone(line["damage"])
        toks = imp.tokenise_inscription(tx, secs)
        self.assertEqual([t["raw"] for t in toks], ["harija", "leugaz"])
        tx_bytes = tx.encode("utf-8")
        for tok in toks:
            s, e = tok["span"]["start"], tok["span"]["end"]
            self.assertEqual(tx_bytes[s:e].decode("utf-8"), tok["raw"])

    def test_vocabulary_helpers(self) -> None:
        vocab = imp.load_vocabulary()
        self.assertEqual(imp.translate_vocab(vocab, "object_type", "kam"), "comb")
        self.assertEqual(imp.translate_vocab(vocab, "object_type", "runsten"), "runestone")
        self.assertEqual(imp.translate_vocab(vocab, "object_type", "ask"), "box")
        self.assertEqual(imp.translate_vocab(vocab, "material", "ask"), "ash")
        self.assertIsNone(imp.translate_vocab(vocab, "material", None))
        with self.assertRaises(KeyError):
            imp.translate_vocab(vocab, "object_type", "okänd_sak")


if __name__ == "__main__":
    unittest.main()
