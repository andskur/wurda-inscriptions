# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/link_inscriptions.py."""

from __future__ import annotations

import unittest

import link_inscriptions as lnk


class LinkHelpersTests(unittest.TestCase):
    def test_fold_lemma(self) -> None:
        self.assertEqual(lnk.fold_lemma("*harjaz"), "harjaz")
        self.assertEqual(lnk.fold_lemma("swēbaharjaz"), "swebaharjaz")
        self.assertEqual(lnk.fold_lemma("þrīz"), "þriz")
        self.assertEqual(lnk.fold_lemma("gandaz"), "gandaz")

    def test_classify_link_kind(self) -> None:
        self.assertEqual(lnk.classify_link_kind("harja", "harjaz"), "direct")
        self.assertEqual(lnk.classify_link_kind("swabaharjaz", "harjaz"), "compound")
        self.assertEqual(lnk.classify_link_kind("swabaharjaz", "swēbaz"), "compound")
        self.assertEqual(lnk.classify_link_kind("swabaharjaz", "swēbaharjaz"), "direct")
        self.assertEqual(lnk.classify_link_kind("ungandiz", "gandaz"), "compound")
        self.assertEqual(lnk.classify_link_kind("erilaz", "erlaz"), "direct")
        self.assertEqual(lnk.classify_link_kind("alu", "alu"), "direct")

    def test_is_affix_term(self) -> None:
        self.assertTrue(lnk.is_affix_term("-ᛖ"))
        self.assertTrue(lnk.is_affix_term("ᚨᛚᛃᚨ-"))
        self.assertTrue(lnk.is_affix_term("*ᚺᛖᚱᚢᛉ"))
        self.assertFalse(lnk.is_affix_term("ᚺᚨᚱᛃᚨ"))

    def test_translit_term_transitional(self) -> None:
        replaced, used = lnk.translit_term_transitional("ᛖᚴᛡ")
        self.assertEqual(replaced, "ᛖᚲᚨ")
        self.assertEqual(used, ["\u16b4", "\u16e1"])
        none_rep, none_used = lnk.translit_term_transitional("ᚨᛚᚢ")
        self.assertIsNone(none_rep)
        self.assertEqual(none_used, [])


if __name__ == "__main__":
    unittest.main()
