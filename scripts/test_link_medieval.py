# SPDX-License-Identifier: MPL-2.0
"""Unit tests for medieval FVN -> Old Norse lexicon linking rules."""

from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import link_medieval as lm

ROOT = pathlib.Path(__file__).resolve().parent.parent


class LinkMedievalTests(unittest.TestCase):
    def test_latin_inscription_and_latin_tokens_never_link(self) -> None:
        wl = {("guð", False): [(frozenset(), "non/gud-1")], ("kross", False): [(frozenset(), "non/kross-1")]}
        entries = {
            "non/gud-1": {"id": "non/gud-1", "lemma": "guð", "pos": "NOUN"},
            "non/kross-1": {"id": "non/kross-1", "lemma": "kross", "pos": "NOUN"},
        }
        by_form = {"guð": {"non/gud-1"}, "kross": {"non/kross-1"}}

        # Entire inscription marked Latin
        tok = {"raw": "guþ", "fvn": "guð", "is_name": False, "unlinked_reason": None}
        self.assertEqual(lm.decide_token(tok, "latin", "N 1", wl, entries, by_form)[0], "excluded")

        # Latin capitals inside braces in a Norse/mixed inscription
        tok_cap = {"raw": "{KROSS}", "fvn": "kross", "is_name": False, "unlinked_reason": "latin_script"}
        self.assertEqual(lm.decide_token(tok_cap, "non", "N 2", wl, entries, by_form)[0], "excluded")

        # Latin text token in mixed inscription
        tok_lat = {"raw": "crux", "fvn": "kross", "is_name": False, "unlinked_reason": "latin_text"}
        self.assertEqual(lm.decide_token(tok_lat, "mixed", "N 3", wl, entries, by_form)[0], "excluded")

        # Futhark row token
        tok_fut = {"raw": "fuþork", "fvn": None, "is_name": False, "unlinked_reason": "futhark_row"}
        self.assertEqual(lm.decide_token(tok_fut, "non", "N 4", wl, entries, by_form)[0], "excluded")

    def test_unique_match_outside_word_list_is_proposed_only(self) -> None:
        entries = {"non/steinn-1": {"id": "non/steinn-1", "lemma": "steinn", "pos": "NOUN"}}
        by_form = {"stein": {"non/steinn-1"}}
        tok = {"raw": "stain", "fvn": "stein", "is_name": False, "unlinked_reason": "unmatched_pending"}
        status, basis, cands = lm.decide_token(tok, "non", "DR 147", {}, entries, by_form)
        self.assertEqual((status, basis, cands), ("proposed", "fvn_analyse_ambiguous", ["non/steinn-1"]))

    def test_uncertain_and_restored_tokens_excluded(self) -> None:
        wl = {("stein", False): [(frozenset(), "non/steinn-1")]}
        entries = {"non/steinn-1": {"id": "non/steinn-1", "lemma": "steinn", "pos": "NOUN"}}
        for raw, fvn in [("[stain]", "stein"), ("st(a)in", "stein"), ("stain?", "stein"), ("stain", "[stein]")]:
            tok = {"raw": raw, "fvn": fvn, "is_name": False, "unlinked_reason": None}
            self.assertEqual(lm.decide_token(tok, "non", "DR 147", wl, entries, {})[0], "excluded")

    def test_known_medieval_disambiguations(self) -> None:
        wl = lm.load_word_list(ROOT / "data" / "medieval-words.tsv")
        self.assertEqual(lm.find_word_list_entry(wl, "þér", False, "N 195"), "non/thu-1")
        self.assertEqual(lm.find_word_list_entry(wl, "bið", False, "DR EM85;432A"), "non/bidja-1")
        self.assertEqual(lm.find_word_list_entry(wl, "biðið", False, "IS IR;129"), "non/bidja-1")
        self.assertEqual(lm.find_word_list_entry(wl, "gæti", False, "N 368"), "non/gaeta-1")
        self.assertEqual(lm.find_word_list_entry(wl, "reit", False, "N 150"), "non/rita-1")
        self.assertEqual(lm.find_word_list_entry(wl, "hvílir", False, "IS IR;147"), "non/hvila-2")
        self.assertEqual(lm.find_word_list_entry(wl, "liggr", False, "DR 336"), "non/liggja-1")
        self.assertEqual(lm.find_word_list_entry(wl, "ei", False, "N 429"), "non/ei-1")
        self.assertIsNone(lm.find_word_list_entry(wl, "ei", False, "Hs 19"))
        self.assertEqual(lm.find_word_list_entry(wl, "mun", False, "Or Barnes4"), "non/munu-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mun", False, "N B465"), "non/muna-1")
        self.assertIsNone(lm.find_word_list_entry(wl, "sá", False, "N B566"))
        self.assertEqual(lm.find_word_list_entry(wl, "Guð", True, "DR 167"), "non/gud-1")
        self.assertEqual(lm.find_word_list_entry(wl, "Kristr", True, "DR 175"), "non/kristr-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mik", False, "N B13"), "non/ek-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "DR 306"), "non/ek-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "N 636"), "non/ek-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "N B13"), "non/ek-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "N B625"), "non/ek-1")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "DE StOl6"), "non/minn-3")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "N A209"), "non/minn-3")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "N B17"), "non/minn-3")
        self.assertEqual(lm.find_word_list_entry(wl, "mín", False, "N B448"), "non/minn-3")
        self.assertIsNone(lm.find_word_list_entry(wl, "mín", False, "N A248"))
        tok_a248 = {"raw": "min", "fvn": "mín", "is_name": False, "unlinked_reason": None}
        self.assertEqual(lm.decide_token(tok_a248, "non", "N A248", wl, {}, {})[:2], ("excluded", "latin_text"))


if __name__ == "__main__":
    unittest.main()
