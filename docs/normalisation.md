# Rundata Transliteration Normalisation Rules

This document specifies the exact rules implemented in `scripts/normalise.py` for
normalising Rundata 3.1 (`srd2014.zip`) transliteration tokens before comparing
them against Elder Futhark runic forms derived from Wiktionary/lexicon data.

The normaliser changes only editorial markup and case conventions documented in
Rundata 3.1 (`bskr_rdm.pdf`). It never invents readings, corrects spellings, or
alters linguistic content.

## 1. Word separators and markup stripped

Characters treated as word separators (split into separate tokens or stripped if
attached to a word):

- `·`, `:`, `×`, `¤`, `'`, `+`, `÷`

Editorial wrapping characters stripped without changing the underlying letter:

- `(`, `)` (damaged but readable rune)
- `[`, `]` (lost rune supplied from earlier documentation)
- `<`, `>` (cryptic or special rune group)
- `^` (bind-rune marker)
- `|` (variant or reading separator inside a token)
- `¶` (line break marker)

Pure separator/markup fragments (such as `÷]`, `'|`, `|'`, `[·`, `...`, `°`, `¬`)
are skipped during tokenisation in `scripts/import_rundata.py`.

## 2. Case and special letter conventions

Rundata uses uppercase Latin letters for certain Elder Futhark and transitional
runes. The normaliser maps them to lowercase Alphabet `elder-futhark.standard`
transliteration letters:

- `A` -> `a` (non-umlauted/transitional *a*-rune, e.g. `hAriwolAfz`)
- `R` -> `z` (palatal *R* from Elder Futhark *z*, e.g. `hAþuwolAfR`)
- `ñ` -> `ŋ` (ingwaz)
- Other uppercase letters `B`, `C`, `D`, `E`, `F`, `G`, `H`, `I`, `J`, `K`, `L`,
  `M`, `N`, `O`, `P`, `Q`, `S`, `T`, `U`, `W`, `Z` -> lowercase equivalent.

The strict Elder Futhark transliteration alphabet accepted for automatic
`sources_agree` matching is:

`f u þ a r k g w h n i j ï p z s t b e m l ŋ o d`

## 3. Variant readings (`/`)

When Rundata encodes alternative readings separated by `/`, each alternative is
cleaned independently:

- Damaged or uncertain variants containing `-`, `...`, or `?` are ignored when
  building clean comparison candidates.
- The first clean variant is stored as `token.normalised` for reference.
- If the raw token contained any lacuna (`-`, `...`) or uncertainty marker (`?`),
  the token is NOT eligible for automatic `sources_agree` acceptance; it receives
  `unlinked_reason` of `lacuna` or `uncertain_reading` (or carries proposed links
  only when applicable).

## 4. Non-lexical and special classifications

Before matching against dictionary forms, tokens are classified as:

- `latin_script`: contains `{` or `}` (Latin capitals or Roman numerals).
- `futhark_row`: normalised form starts with `fuþark` and has length >= 12
  (for example `G 88` Kylver stone).
- `lacuna`: contains `-` or `...`.
- `uncertain_reading`: contains `?`, or contains characters outside the strict
  24-letter Elder Futhark transliteration alphabet.
- `non_lexical`: empty or pure punctuation/markup.

## 5. Transitional Unicode runes in Wiktionary (proposed only)

Some unstarred `gmq-pro` runic forms in the Wiktionary `2026-10-01` extract use
six transitional or Younger Futhark Unicode characters outside Alphabet's strict
24-letter `elder-futhark.standard` profile:

| Code point | Character | Transitional mapping |
| --- | --- | --- |
| `U+16B4` | `ᚴ` | `k` (Younger kaun) |
| `U+16BB` | `ᚻ` | `h` (double-bar haegl) |
| `U+16BC` | `ᚼ` | `h` (Younger hagall) |
| `U+16CB` | `ᛋ` | `s` (alternate sowilo/sigel) |
| `U+16E1` | `ᛡ` | `a` (transitional jara-derived *A*) |
| `U+16E6` | `ᛦ` | `z` (Younger *R* from Elder *z*) |

Matches that require these transitional mappings are **never** auto-accepted.
They are emitted as `status: "proposed"` links and listed in the maintainer
review file (`docs/review-2026-12-19.md`).
