# Viking Age Links Report

- Lexicon release pack: `2026.12.25-4` (SHA-256 `0d7d8b9046f40b0cece7599d86fd523925d25d41cf927aea564eb183ca245a64`)
- Viking Age records (`inscriptions-viking/`): **3,400**
- Records with at least one accepted link: **1,696** (after `link_gotland.py`; `1,693` from `link_viking_age.py`)
- Total tokens: **34,187**
- Tokens with no aligned FVN reading: **13,710**
- Tokens skipped as uncertain or supplied: **3,929**
- Accepted links (`translated_word_list`): **11,660** across **267** distinct dictionary entries and **451** distinct word types (after `link_gotland.py`; `11,582` from `link_viking_age.py`)
- Proposed tokens: **1,767** (1,141 common words, 626 proper names)
- Unlinked tokens: **3,199** (260 common words, 2,939 proper names)

## Root cause of prior wrong links

Previously, `fvn_analyse_unique` accepted a link whenever only one dictionary entry matched. That failed whenever the correct Old Norse word existed in the dictionary without stored inflected forms (such as `biðja`, `sinn`, `skipta`, `bryti`, `ljá`, `skríða`, `liggja`, and `þǫkk`), leaving a homograph as the sole match (`bað` bath, `sinni` companion, `skipti` division, `brytja` to chop, `lé` scythe, `skreið` shoal of fish, `lá` shoal water, `þakka` to thank).

## New rule

Every accepted link must come from `data/viking-words.tsv` (`basis = "translated_word_list"`), checked against the Rundata English translation on the inscriptions where the word appears (with per-inscription overrides where a form stands for different entries, such as `bjargi`, `hjalp`, and `arfi`). Zero links are accepted solely because one entry matched, and zero links are marked as reviewed by a person.

### Corrections verified

- All 17 wrong word pairs identified in the Stage 5 audit are fixed or demoted:
  - `bað` -> `non/bidja-1` (DR 42, U 4, U 544, U 1102)
  - `sinnar` -> `non/sinn-4` (N A53, U 29, U 312, U 489, Vg 184)
  - `skipti`, `skiptum` -> `non/skipta-1` (Sö 163, Sö 165, N 540)
  - `kristnum` -> `non/kristinn-1` (U 457, U 719)
  - `brytja` -> `non/bryti-1` (DR 40)
  - `gildar` -> proposed only, not `non/gildr-1` (U 379)
  - `lé` -> `non/lja-2` (U 160)
  - `getit` -> `non/geta-1` (U 226)
  - `skreið` -> `non/skrida-2` (U 214)
  - `brotna` -> `non/brjota-1` (Sö 106)
  - `þakka` -> `non/thokk-1` (N A53, U 1033)
  - `því` -> `non/sa-1` (DR 83, twice)
  - `hugat` -> `non/hyggja-2` (Sö 175)
  - `spýta` -> proposed only, not `non/spyta-1` (DR AUD1995;281)
  - `lá` -> `non/liggja-1` (IR 12)
  - `líkaði` -> proposed only, not `non/lika-2` (DR EM85;348)
  - `it` -> `non/inn-5` (Sö 41); `Bo Boije4` kept proposed
- `harða` ("very", 35 tokens) -> `non/hardla-1` (the existing Old Norse adverb entry whose Zoega sense `s2` already records `harða: adv. very (= harðla).`).
- Extra collisions fixed with per-inscription overrides: `bjargi` (`DR 295` -> `non/bjarg-1`, others -> `non/bjarga-1`), `hjalp` (`DR EM85;151B` -> `non/hjalp-1`, `Sö 165` -> `non/hjalpa-1`), `arfi` (`U 29`, `U 332` -> `non/arfr-1`, `U 259` -> `non/arfi-1`).
- Doubtful words kept as proposals: `ginna` (Sö 196), `tryggu` (IM MM138), `víf` (Sm 144), `hvast` (N A281).
- Ambiguous high-frequency forms kept as proposals: `at`, `á`, `er`, `en`, `reist`, `þá`, `ver`, `markaði`, `lagi`, `mót`, `ráð`.
- Frequent words added through `data/viking-words.tsv` include `ok`, `eptir`, `sinn`, `lét`, `rúnar`, `hjalpi`, `ǫnd`, `þenna`, `hjó`, `brœðr`, `kuml`, and religious names (`Guð`, `Kristr`).

## Remaining unlinked common words (top 25)

No clearly read common word occurring 5 times or more remains unlinked.

| Word (normalised FVN) | Count |
| --- | --- |
| `síns` | 4 |
| `sankta` | 4 |
| `hins` | 4 |
| `sitr` | 4 |
| `fjóra` | 4 |
| `fórst` | 4 |
| `óníðingr` | 3 |
| `môrkuðu` | 3 |
| `liggr` | 3 |
| `endaðr` | 3 |
| `tinnu` | 2 |
| `heimþegi` | 2 |
| `kumls` | 2 |
| `heðan` | 2 |
| `drengjar` | 2 |
| `víkingu` | 2 |
| `þik` | 2 |
| `ilt` | 2 |
| `sárþvara` | 2 |
| `réttar` | 2 |
| `tvisgildan` | 2 |
| `ljóðrétti` | 2 |
| `innt` | 2 |
| `helgat` | 2 |
| `snáld` | 2 |
