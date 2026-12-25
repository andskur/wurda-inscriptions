# SPDX-License-Identifier: MPL-2.0
"""Unit tests for Viking Age FVN -> Old Norse lexicon linking rules."""

from __future__ import annotations

import pathlib
import unittest

import link_viking_age as lv

ROOT = pathlib.Path(__file__).resolve().parent.parent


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

    def test_unique_match_not_in_word_list_is_proposed_only(self) -> None:
        entries = {
            "non/steinn-1": {"id": "non/steinn-1", "lemma": "steinn", "pos": "NOUN"},
            "non/sina-1": {"id": "non/sina-1", "lemma": "sina", "pos": "NOUN"},
        }
        by_form = {"stein": {"non/steinn-1"}, "sina": {"non/sina-1"}}

        # Without word list verification, even a unique diacritic-exact match is proposed only.
        status, basis, cands, _ = lv.decide_token(
            "stein",
            False,
            [{"entry_id": "non/steinn-1"}],
            [],
            entries,
            by_form,
            signum="DR 1",
            word_list={},
        )
        self.assertEqual((status, basis, cands), ("proposed", "fvn_analyse_ambiguous", ["non/steinn-1"]))

        # With word list verification, it is accepted with basis translated_word_list.
        wl = {("stein", False): [(frozenset(), "non/steinn-1")]}
        status, basis, cands, _ = lv.decide_token(
            "stein",
            False,
            [{"entry_id": "non/steinn-1"}],
            [],
            entries,
            by_form,
            signum="DR 1",
            word_list=wl,
        )
        self.assertEqual((status, basis, cands), ("accepted", "translated_word_list", ["non/steinn-1"]))

        status, basis, cands, _ = lv.decide_token(
            "sína",
            False,
            [{"entry_id": "non/sina-1"}],
            [],
            entries,
            by_form,
            signum="DR 1",
            word_list={},
        )
        self.assertEqual((status, basis, cands), ("proposed", "fvn_analyse_ambiguous", ["non/sina-1"]))

    def test_viking_word_list_fixes_all_known_wrong_links(self) -> None:
        wl = lv.load_word_list(ROOT / "data" / "viking-words.tsv")
        expected = [
            ("bað", False, "DR 42", "non/bidja-1"),
            ("sinnar", False, "N A53", "non/sinn-4"),
            ("skipti", False, "Sö 163", "non/skipta-1"),
            ("skiptum", False, "N 540", "non/skipta-1"),
            ("kristnum", False, "U 457", "non/kristinn-1"),
            ("brytja", False, "DR 40", "non/bryti-1"),
            ("gildar", False, "U 379", None),
            ("lé", False, "U 160", "non/lja-2"),
            ("getit", False, "U 226", "non/geta-1"),
            ("skreið", False, "U 214", "non/skrida-2"),
            ("brotna", False, "Sö 106", "non/brjota-1"),
            ("þakka", False, "N A53", "non/thokk-1"),
            ("því", False, "DR 83", "non/sa-1"),
            ("því", False, "U 226", "non/thvi-1"),
            ("hugat", False, "Sö 175", "non/hyggja-2"),
            ("spýta", False, "DR AUD1995;281", None),
            ("lá", False, "IR 12", "non/liggja-1"),
            ("líkaði", False, "DR EM85;348", None),
            ("it", False, "Sö 41", "non/inn-5"),
            ("it", False, "Bo Boije4", None),
            ("harða", False, "DR 115", "non/hardla-1"),
            ("ginna", False, "Sö 196", None),
            ("tryggu", False, "IM MM138", None),
            ("víf", False, "Sm 144", None),
            ("hvast", False, "N A281", None),
            ("bjargi", False, "DR 295", "non/bjarg-1"),
            ("bjargi", False, "Ög 99", "non/bjarga-1"),
            ("hjalp", False, "DR EM85;151B", "non/hjalp-1"),
            ("hjalp", False, "Sö 165", "non/hjalpa-1"),
            ("arfi", False, "U 29", "non/arfr-1"),
            ("arfi", False, "U 259", "non/arfi-1"),
            # Frequent words
            ("ok", False, "DR 1", "non/ok-2"),
            ("sinn", False, "DR 1", "non/sinn-4"),
            ("eptir", False, "DR 1", "non/eptir-2"),
            ("lét", False, "DR 212", "non/lata-1"),
            ("hjalpi", False, "DR 212", "non/hjalpa-1"),
            ("ǫnd", False, "DR 378", "non/ond-2"),
            ("rúnar", False, "DR 212", "non/run-1"),
            ("þenna", False, "DR 1", "non/thessi-1"),
            ("hjó", False, "DR 26", "non/hoggva-1"),
            ("brœðr", False, "DR 160", "non/brodir-1"),
            ("kuml", False, "DR 110", "non/kumbl-1"),
            # Ambiguous homographs kept unlisted
            ("at", False, "DR 140", None),
            ("en", False, "DR 216", None),
            ("er", False, "DR 1", None),
            ("á", False, "DR 1", None),
            ("reist", False, "DR 188", None),
            ("ver", False, "DR 155", None),
            # Religious names vs common names
            ("guð", True, "DR 259", "non/gud-1"),
            ("kristr", True, "DR 212", "non/kristr-1"),
            ("ulfr", True, "DR 329", None),
        ]
        for form, is_name, signum, want in expected:
            got = lv.lookup_word_list(wl, lv.norm_fvn(form), is_name, signum)
            self.assertEqual(got, want, f"{form} (name={is_name}) on {signum}: got {got}, want {want}")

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
