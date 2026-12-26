# Medieval Runic Corpus Links

Links for the 2,462 non-Gotland medieval and undated inscriptions in `inscriptions-medieval/` against Old Norse lexicon release pack `2026.12.25-4` (`30,737` entries, SHA-256 `0d7d8b9046f40b0cece7599d86fd523925d25d41cf927aea564eb183ca245a64`).

## Method

- Script: `scripts/link_medieval.py`
- Verified word table: `data/medieval-words.tsv` (`343` rows after removing human-name `Þórr`)
- Accepted link basis: `translated_word_list` (never `reviewed`, never auto-accepted just because one dictionary entry matched)
- Exclusions enforced before lookup:
  - Inscriptions with `language == "latin"` (`164` inscriptions, `0` links)
  - Tokens marked `latin_script` (Latin capitals in `{ }`, `340` tokens, `0` links)
  - Tokens marked `latin_text` (`1,703` tokens, `0` links)
  - Tokens marked `futhark_row` (`157` tokens, `0` links)
  - Tokens marked `uncertain_reading` or containing `()`, `[]`, `?`, `<>`, `...`, `--` (`2,472` tokens, `0` links)
- Proper names preserve capitalisation (`is_name == true`) and match only dedicated name or deity entries.

## Counts

| Metric | Count |
| --- | ---: |
| Medieval and undated records | 2,462 |
| Tokens | 11,873 |
| Accepted links (`translated_word_list`) | 1,801 |
| Distinct linked lexicon entries | 246 |
| Inscriptions with at least one accepted link | 579 |
| Proposed tokens (unlisted dictionary hits) | 1,207 (1,043 common, 164 names) |
| Unlinked tokens | 4,193 (3,475 common, 718 names) |
| Excluded tokens | 4,672 (157 futhark, 340 `{ }` Latin capitals, 1,703 Latin text, 2,472 uncertain/restored) |
| Rare pool (`< 10` inscriptions per entry) | 493 links (208 entries) |
| Frequent pool (`>= 10` inscriptions per entry) | 1,308 links (38 entries) |
| Forbidden links (Latin, `{ }`, futhark, `reviewed`, non-table accepted) | 0 |

## Key Medieval Disambiguations

- `þér`: all 13 medieval occurrences are dative singular of `þú` (`non/thu-1`), not nominative plural `þér` (`non/ther-2`).
- `bið` and `biðið`: mapped to `non/bidja-1` ("pray, ask"), not `non/bid-1` or `non/bida-1`.
- `ei`: mapped to `non/ei-1` ("ever") only on `N 429`; left unlisted on `DE StOl6` and `Hs 19` where it negates ("not").
- `mun`: mapped to `non/munu-1` ("will") on `Or Barnes4`, and to `non/muna-1` ("remember") on `N B465` and `Vg 279`.
- `sá`: excluded on `N B566` where the riddle mixes `sá` ("that") and `sá` ("saw").
- `því`: excluded where it functions as dative of `þat` rather than the adverb "therefore".
- `mær`: verified as `non/maer-2` ("maid, virgin").
- `mér`, `þik`, `þín`, `oss`, `þeim`, `þeira`: mapped to their base pronoun entries (`non/ek-1`, `non/thu-1`, `non/ver-3`, `non/their-1`) because those inflected forms have no standalone entries.
- `Þórr` on `N B599` (a list of personal names) is omitted rather than linked to the god entry `non/thorr-1`.

## Sample Checks (Seed `20261225`)

- Rare sample (`< 10` inscriptions per entry): `197 / 200` (`98.5%`) verified directly from Rundata English/Norwegian translation; the remaining 3 (`N B570 fór`, `N B181 hjó`, `N B572 um`) have blank or partial English translations in Rundata and agree with the FVN text (`200 / 200`, `100.0%`). See `reports/medieval-links-sample-200-rare.md`.
- Frequent sample (`>= 10` inscriptions per entry): `100 / 100` (`100.0%`) verified directly from Rundata English/Norwegian translation. See `reports/medieval-links-sample-100-frequent.md`.
