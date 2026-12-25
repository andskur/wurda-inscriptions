# SPDX-License-Identifier: MPL-2.0
"""Unit tests for the medieval inscriptions of Gotland and their links."""

from __future__ import annotations

import json
import pathlib
import unittest

import import_gotland as imp_g
import link_gotland as link_g

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(folder: str, rec_id: str) -> dict:
    return json.loads((ROOT / folder / f"{rec_id}.json").read_text(encoding="utf-8"))


def linked(rec: dict) -> dict[str, str]:
    return {t["raw"]: t["links"][0]["entry"] for t in rec["tokens"] if t["links"]}


class ImportTests(unittest.TestCase):
    def test_selects_medieval_and_undated_gotland(self) -> None:
        self.assertTrue(imp_g.is_medieval_or_undated_gotland("G 13 M", "M trol. 1300-t"))
        self.assertTrue(imp_g.is_medieval_or_undated_gotland("G 357 M?", "M? Ej äldre än 1500-t"))
        self.assertTrue(imp_g.is_medieval_or_undated_gotland("G 279", "?"))
        self.assertFalse(imp_g.is_medieval_or_undated_gotland("G 110 $", "V"))
        self.assertFalse(imp_g.is_medieval_or_undated_gotland("Gs 1 M", "M"))
        self.assertFalse(imp_g.is_medieval_or_undated_gotland("G 202 †SENTIDA", "Sentida 1568, 1621"))

    def test_damaged_places_keep_the_words_aligned(self) -> None:
        words = imp_g.align("ok : ... : giera : stain", "ok ... gera stein")
        self.assertEqual(list(words.values()), ["ok", "...", "gera", "stein"])

    def test_a_section_with_another_word_count_stays_open(self) -> None:
        words = imp_g.align("§A ok : stain §B hialbi", "§A ok þenna stein §B hjalpi")
        self.assertEqual(list(words.values()), ["hjalpi"])


class LinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.words = link_g.load_words(ROOT / link_g.WORDS)

    def test_lookalikes_go_to_the_word_that_is_meant(self) -> None:
        for fvn, entry in (("sál", "non/sal-2"), ("hér", "non/her-1"), ("Biðið", "non/bidja-1")):
            self.assertEqual(link_g.find_entry(self.words, fvn, False, "G 1"), entry)

    def test_a_word_with_two_meanings_depends_on_the_inscription(self) -> None:
        self.assertEqual(link_g.find_entry(self.words, "á", False, "G 240"), "non/eiga-2")
        self.assertEqual(link_g.find_entry(self.words, "á", False, "G 319"), "non/a-11")
        self.assertIsNone(link_g.find_entry(self.words, "á", False, "G 247"))

    def test_a_name_is_never_the_common_noun(self) -> None:
        self.assertEqual(link_g.find_entry(self.words, "Ólafr", True, "G 15"), "non/olafr-1")
        self.assertIsNone(link_g.find_entry(self.words, "stein", True, "G 15"))
        self.assertIsNone(link_g.find_entry(self.words, "Hvatr", True, "G 97"))

    def test_steinn_is_linked_in_both_periods(self) -> None:
        self.assertEqual(linked(load("inscriptions-gotland", "g-11"))["stain"], "non/steinn-1")
        self.assertEqual(linked(load("inscriptions-viking", "g-110"))["stainin"], "non/steinn-1")

    def test_links_of_the_other_rule_stay_where_the_word_list_has_none(self) -> None:
        path = ROOT / "inscriptions-viking" / "g-40.json"
        rec = json.loads(path.read_text(encoding="utf-8"))
        link_g.link_record(rec, self.words)
        horse = next(t for t in rec["tokens"] if t["raw"] == "iu")
        self.assertEqual([ln["entry"] for ln in horse["links"]], ["non/jor-1"])
        self.assertIn("data/viking-words.tsv", horse["links"][0]["why"])
        self.assertIsNone(horse["unlinked_reason"])

    def test_unread_runes_are_not_linked(self) -> None:
        for path in (ROOT / "inscriptions-gotland").glob("*.json"):
            for tok in json.loads(path.read_text(encoding="utf-8"))["tokens"]:
                if tok["links"]:
                    self.assertNotRegex(tok["raw"], link_g.UNREAD_RE)

    def test_committed_links_match_the_word_list(self) -> None:
        for folder in link_g.FOLDERS:
            for path in sorted((ROOT / folder).glob("g-*.json")):
                rec = json.loads(path.read_text(encoding="utf-8"))
                before = json.dumps(rec)
                link_g.link_record(rec, self.words)
                self.assertEqual(before, json.dumps(rec), path.name)


if __name__ == "__main__":
    unittest.main()
