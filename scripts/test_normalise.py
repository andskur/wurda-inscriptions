# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/normalise.py."""

from __future__ import annotations

import unittest

import normalise as norm


class NormaliseTests(unittest.TestCase):
    def test_plain_word(self) -> None:
        self.assertEqual(norm.normalise_token("harja"), ("harja", ["harja"], None))

    def test_brackets_and_separators(self) -> None:
        self.assertEqual(norm.normalise_token("[ek"), ("ek", ["ek"], None))
        self.assertEqual(norm.normalise_token("tawido]"), ("tawido", ["tawido"], None))
        self.assertEqual(norm.normalise_token("su(e)us"), ("sueus", ["sueus"], None))
        self.assertEqual(norm.normalise_token("e^r^ilaz"), ("erilaz", ["erilaz"], None))

    def test_uppercase_and_eng_conventions(self) -> None:
        self.assertEqual(
            norm.normalise_token("hAriwolAfz"),
            ("hariwolafz", ["hariwolafz"], None),
        )
        self.assertEqual(
            norm.normalise_token("hAþuwolAfR"),
            ("haþuwolafz", ["haþuwolafz"], None),
        )
        self.assertEqual(
            norm.normalise_token("iñg"),
            ("iŋg", ["iŋg"], None),
        )

    def test_futhark_row(self) -> None:
        primary, _variants, reason = norm.normalise_token("(f)uþarkg(w)hni(j)pïzstbemlñdo")
        self.assertEqual(primary, "fuþarkgwhnijpïzstbemlŋdo")
        self.assertEqual(reason, "futhark_row")

    def test_lacuna_and_uncertain(self) -> None:
        self.assertEqual(norm.normalise_token("---"), (None, [], "lacuna"))
        self.assertEqual(norm.normalise_token("?"), (None, [], "uncertain_reading"))
        self.assertEqual(norm.normalise_token("h---a"), (None, [], "lacuna"))

    def test_latin_block(self) -> None:
        self.assertEqual(norm.normalise_token("{NIC}"), (None, [], "latin_script"))

    def test_variant_reading_with_damage(self) -> None:
        primary, variants, reason = norm.normalise_token(".../awiñs/lw?(k)")
        self.assertEqual(primary, "awiŋs")
        self.assertEqual(variants, ["awiŋs"])
        self.assertEqual(reason, "uncertain_reading")


if __name__ == "__main__":
    unittest.main()
