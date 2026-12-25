# SPDX-License-Identifier: MPL-2.0
"""Unit tests for Viking Age FVN -> Old Norse lexicon linking rules."""

from __future__ import annotations

import unittest

import link_viking_age as lv


class LinkVikingTests(unittest.TestCase):
    def test_norm_fvn_and_punct(self) -> None:
        self.assertEqual(lv.norm_fvn("Fôður"), "fǫður")
        self.assertEqual(lv.strip_fvn_punct('"Haraldr,'), "Haraldr")

    def test_uncertain_or_supplied_skipped(self) -> None:
        self.assertTrue(lv.is_uncertain_or_supplied("ris", "[létu]"))
        self.assertTrue(lv.is_uncertain_or_supplied("krin", "[hann(?)]"))
        self.assertTrue(lv.is_uncertain_or_supplied("...--", "stein"))
        self.assertTrue(lv.is_uncertain_or_supplied("(u)(k)", "rún"))
        self.assertFalse(lv.is_uncertain_or_supplied("stain", "stein"))

    def test_compound_prefix_drop_blocks_fenrisulfr(self) -> None:
        self.assertTrue(lv.is_compound_prefix_drop("Fenrisúlfr", "ulfr"))
        self.assertFalse(lv.is_compound_prefix_drop("ulfr", "ulfr"))
        self.assertFalse(lv.is_compound_prefix_drop("steinn", "stein"))

    def test_proper_name_never_links_common_noun_and_propn_is_proposed(self) -> None:
        entries = {
            "non/ulfr-1": {"id": "non/ulfr-1", "lemma": "ulfr", "pos": "NOUN"},
            "non/helga-1": {"id": "non/helga-1", "lemma": "Helga", "pos": "PROPN"},
        }
        status, basis, cands, _ = lv.decide_token(
            "ulfr",
            True,
            [{"entry_id": "non/ulfr-1"}],
            ["non/ulfr-1"],
            entries,
            {},
        )
        self.assertEqual((status, basis, cands), ("unlinked", "name_unmatched", []))

        status, basis, cands, _ = lv.decide_token(
            "helga",
            True,
            [{"entry_id": "non/helga-1"}],
            ["non/helga-1"],
            entries,
            {},
        )
        self.assertEqual((status, basis, cands), ("proposed", "fvn_name_unmatched", ["non/helga-1"]))

    def test_unique_diacritic_exact_accepted_and_fold_only_proposed(self) -> None:
        entries = {
            "non/steinn-1": {"id": "non/steinn-1", "lemma": "steinn", "pos": "NOUN"},
            "non/sina-1": {"id": "non/sina-1", "lemma": "sina", "pos": "NOUN"},
        }
        by_form = {"stein": {"non/steinn-1"}, "sina": {"non/sina-1"}}

        status, basis, cands, _ = lv.decide_token(
            "stein",
            False,
            [{"entry_id": "non/steinn-1"}],
            [],
            entries,
            by_form,
        )
        self.assertEqual((status, basis, cands), ("accepted", "fvn_analyse_unique", ["non/steinn-1"]))

        status, basis, cands, _ = lv.decide_token(
            "sína",
            False,
            [{"entry_id": "non/sina-1"}],
            [],
            entries,
            by_form,
        )
        self.assertEqual((status, basis, cands), ("proposed", "fvn_analyse_ambiguous", ["non/sina-1"]))

    def test_ambiguous_word_records_all_candidates_as_proposed(self) -> None:
        entries = {
            "non/at-1": {"id": "non/at-1", "lemma": "at", "pos": "ADP"},
            "non/at-2": {"id": "non/at-2", "lemma": "at", "pos": "SCONJ"},
        }
        status, basis, cands, _ = lv.decide_token(
            "at",
            False,
            [{"entry_id": "non/at-1"}, {"entry_id": "non/at-2"}],
            [],
            entries,
            {},
        )
        self.assertEqual(
            (status, basis, cands),
            ("proposed", "fvn_analyse_ambiguous", ["non/at-1", "non/at-2"]),
        )


if __name__ == "__main__":
    unittest.main()
