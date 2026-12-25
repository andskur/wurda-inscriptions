# Viking Age Links Report

- Lexicon preview pack: `2026.12.24-1`
- Viking Age records (`inscriptions-viking/`): **3400**
- Records with at least one accepted link: **1523**
- Total tokens: **34187**
- Tokens with no aligned FVN reading: **14114**
- Tokens skipped as uncertain or supplied: **3578**
- Accepted links (`fvn_analyse_unique`): **5169** (275 distinct word types)
- Proposed tokens: **6642** (6001 common words, 641 proper names)
- Unlinked tokens: **4684** (1312 common words, 3372 proper names)

## Rules

- `fvn_analyse_unique` (**accepted**, 99.50% on translated sample rows / 99.00% strict): unique non-guess match in `wurda analyse --lang non` combined with exact-lemma lookup, diacritic-exact lemma or stored form match, compound-prefix-drop filter applied, non-name (`is_name == false`), clearly read and unsupplied token.
- `fvn_name_unmatched` (**proposed only**): proper-name tokens (`is_name == true`) with one or more `PROPN` candidates. Demoted from accepted because exact-lemma `PROPN` matching scored 20/21 (95.24% < 98%) in two separate samples due to Old Norse weak masculine/feminine oblique collisions (`Gunni`/`Gunnr`, `Helgi`/`Helga`). Proper names never link to common nouns.
- `fvn_analyse_ambiguous` (**proposed only**): common-word tokens with multiple candidates or fold-only matches. All candidates are preserved.

## Top 50 unlinked common words

| Word (normalised FVN) | Count |
| --- | --- |
| `þenna` | 508 |
| `hans` | 144 |
| `þessa` | 69 |
| `kuml` | 67 |
| `hjó` | 56 |
| `brœðr` | 49 |
| `þessar` | 39 |
| `þeira` | 36 |
| `þetta` | 19 |
| `tvá` | 9 |
| `hennar` | 8 |
| `þeim` | 7 |
| `sjalfan` | 7 |
| `þann` | 7 |
| `endaðist` | 7 |
| `dó` | 6 |
| `hon` | 5 |
| `þróttar` | 5 |
| `síns` | 4 |
| `sankta` | 4 |
| `hins` | 4 |
| `óníðingr` | 4 |
| `sitr` | 4 |
| `fjóra` | 4 |
| `fórst` | 4 |
| `mǫrkuðu` | 3 |
| `liggr` | 3 |
| `endaðr` | 3 |
| `þessir` | 3 |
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
| `beggja` | 2 |
| `hvalf` | 2 |
| `hæfan` | 2 |
| `virðskum` | 2 |
| `sírún/sírýn` | 2 |
| `fœðir` | 2 |
