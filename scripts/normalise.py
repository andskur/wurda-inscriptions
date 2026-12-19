#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Normalise Rundata Proto-Norse transliteration tokens for lexicon comparison.

Implements the markup and case conventions from Rundata 3.1 (bskr_rdm.pdf).
Does not alter linguistic content or invent readings.
"""

from __future__ import annotations

import re

# Word separator characters defined in Rundata 3.1 (bskr_rdm.pdf p. 3).
SEPARATORS = set("·:×¤'+÷")

# Characters representing pure markup/wrapping removed during normalisation.
MARKUP_STRIP = set("()[]<>^|¶")

# Transitional/uppercase Rundata Elder Futhark conventions mapped to lowercase
# Alphabet elder-futhark.standard letters.
RUNDATA_CHAR_MAP = {
    "A": "a",
    "B": "b",
    "C": "c",
    "D": "d",
    "E": "e",
    "F": "f",
    "G": "g",
    "H": "h",
    "I": "i",
    "J": "j",
    "K": "k",
    "L": "l",
    "M": "m",
    "N": "n",
    "O": "o",
    "P": "p",
    "Q": "q",
    "R": "z",
    "S": "s",
    "T": "t",
    "U": "u",
    "W": "w",
    "Z": "z",
    "ñ": "ŋ",
}

# Valid lowercase Elder Futhark transliteration characters (Alphabet standard).
ELDER_TRANSLIT_CHARS = set("fuþarkgwhnijïpzstbemlŋod")

# Runic characters in Wiktionary gmq-pro descendants outside strict Elder Futhark.
# Documented in docs/normalisation.md as transitional/variant Unicode forms.
TRANSITIONAL_RUNE_MAP = {
    "\u16b4": "k",  # Younger kaun
    "\u16bb": "h",  # Double-bar haegl
    "\u16bc": "h",  # Younger hagall
    "\u16cb": "s",  # Alternate sowilo/sigel
    "\u16e1": "a",  # Transitional ior/jara-derived A
    "\u16e6": "z",  # Younger R (from Elder z)
}


def has_latin_block(raw: str) -> bool:
    """Return True if a raw token contains Latin-capital {..} markup."""
    return "{" in raw or "}" in raw


def has_lacuna(raw: str) -> bool:
    """Return True if a raw token contains missing/unreadable rune markers."""
    return "-" in raw or "..." in raw


def has_uncertain_marker(raw: str) -> bool:
    """Return True if a raw token contains unreadable '?' markers."""
    return "?" in raw


def is_futhark_row(normalised: str | None) -> bool:
    """Return True if normalised token represents an Elder Futhark row listing."""
    if not normalised:
        return False
    return len(normalised) >= 12 and normalised.startswith("fuþark")


def _clean_single(part: str) -> str:
    out: list[str] = []
    for ch in part:
        if ch in MARKUP_STRIP or ch in SEPARATORS or ch.isspace():
            continue
        if ch in ("-", "?", ".", "°", "¬", "{", "}"):
            continue
        out.append(RUNDATA_CHAR_MAP.get(ch, ch.lower()))
    return "".join(out)


def normalise_token(raw: str) -> tuple[str | None, list[str], str | None]:
    """Normalise a raw Rundata token.

    Returns `(primary_normalised, variants, special_reason)` where:
    - `primary_normalised` is the cleaned lowercase string (or `None` if no
      clean lexical characters remain or token is purely Latin/lacuna/uncertain).
    - `variants` lists all candidate normalised strings when `/` is present.
    - `special_reason` is a pre-linking unlinked reason if the token should
      not be auto-matched (`latin_script`, `futhark_row`, `lacuna`,
      `uncertain_reading`, `non_lexical`), else `None`.
    """
    stripped = raw.strip()
    if not stripped:
        return None, [], "non_lexical"

    if all(ch in SEPARATORS or ch in MARKUP_STRIP or ch in "°¬" for ch in stripped):
        return None, [], "non_lexical"

    if has_latin_block(stripped):
        return None, [], "latin_script"

    raw_parts = [p for p in stripped.split("/") if p.strip()]
    clean_parts: list[str] = []
    for part in raw_parts:
        if has_lacuna(part) or has_uncertain_marker(part):
            continue
        c = _clean_single(part)
        if c and c not in clean_parts:
            clean_parts.append(c)

    if not clean_parts:
        if has_lacuna(stripped):
            return None, [], "lacuna"
        if has_uncertain_marker(stripped):
            return None, [], "uncertain_reading"
        return None, [], "non_lexical"

    primary = clean_parts[0]
    if is_futhark_row(primary):
        return primary, clean_parts, "futhark_row"

    if len(raw_parts) == 1:
        if has_lacuna(stripped):
            return primary, [], "lacuna"
        if has_uncertain_marker(stripped):
            return primary, [], "uncertain_reading"

    if not all(ch in ELDER_TRANSLIT_CHARS for ch in primary):
        return primary, clean_parts, "uncertain_reading"

    if len(raw_parts) > 1 and (has_lacuna(stripped) or has_uncertain_marker(stripped)):
        return primary, clean_parts, "uncertain_reading"

    return primary, clean_parts, None


def strip_word_markup(text: str) -> str:
    """Collapse whitespace around Rundata inline word markup for inspection."""
    return re.sub(r"\s+", " ", text).strip()
