# Younger Futhark Match-Rate Report

Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),
<https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas>.

## Source

- Database: Samnordisk runtextdatabas (Scandinavian Runic-text Database), Uppsala University
- Version: Rundata 3.1 (updated 2018-01-19)
- Archive: `srd2014.zip`
- SHA-256: `7ca23e9ef9355581bacb7dcffe00bf19bbfd67c1f4d4225291b1f0c1f5c3ed2b`
- Licence: `ODbL-1.0 AND DbCL-1.0`

## Selection and filtering

1. Select records from `RUNDATA.xls` where `Period/Datering` matches `\bV\b` (Viking Age).
2. Exclude records with parallel variant sections (`§P` / `§Q`).
3. Tokenise `RUNTEXT` and `FVN` after removing section markers (`§...`) and word dividers; keep records where both have the same token count.
4. Keep only clearly read pairs where the `RUNTEXT` token uses pure 16-rune transliteration (`[fuþoąrkhniastbmlR]+`) and the `FVN` token (lowercase NFC, mapping Rundata `ô` to `ǫ`) uses plain Old Norse letters without brackets, slashes, or uncertainty marks.

## Viking Age corpus counts

- Viking Age (`V`) records: **3,667**
- Records naming `kortkvist` in `Runtyper`: **102**
- Records naming `långkvist` in `Runtyper`: **35**
- Records naming `stavlösa` in `Runtyper`: **16**
- Aligned pure 16-rune token pairs evaluated: **8,212**
- Distinct normalised FVN words evaluated: **1,354**
- Prediction source: **wurda-alphabet engine (cbec3c25124cc79414ee3fa4af3486e695cdb2ae)**
- Engine/Python parity check: **1,354** words checked, **0** mismatches

Note: Rundata names the rune variant for only a small fraction of Viking Age records. Do not use these counts to claim how common a variant was.

## Match rates

| Rule set | Comparison | Exact match | With alternatives |
| --- | --- | ---: | ---: |
| Current rules (split nasal-stop, `ǫ -> a`, word-final `R`, `ok -> auk`) | `r` and `R` merged | 4,583 / 8,212 (55.81%) | 5,487 / 8,212 (66.82%) |
| Current rules (split nasal-stop, `ǫ -> a`, word-final `R`, `ok -> auk`) | strict `r` vs `R` | 4,348 / 8,212 (52.95%) | 5,462 / 8,212 (66.51%) |
| Trial baseline (all nasal-stop omitted, `ǫ -> u`, `ok -> uk`) | `r` and `R` merged | 3,935 / 8,212 (47.92%) | - |

## Key letter checks in Viking Age `RUNTEXT`

- Word-initial `r` vs `R`: `1,851` `r` vs `75` `R` (mostly fragments or acrophonic marks)
- `runar` / `runaR`: {'R': 67, 'r': 24}
- `austr` / `austR`: {'r': 23, 'R': 1}
- Aligned `stein` top spellings: `stain` (175), `stin` (167), `stan` (22), `stn` (10), `sain` (4), `at` (3), `þansi` (3), `istain` (3), `þasi` (2), `tsin` (2)

## Top 30 mismatches (with `r` and `R` merged, after alternatives)

Many top differences reflect genuine Viking Age East/West Norse lexical or dialect variation (for example `eptir` written `iftiR`/`aftiR`, `reisti` vs `risþi`, `sinn` vs `sin`), not rule defects.

| FVN word | Rule prediction | Attested `RUNTEXT` | Count |
| --- | --- | --- | ---: |
| `eptir` | `ibtir` | `iftiR` | 111 |
| `eptir` | `ibtir` | `aftiR` | 49 |
| `reisti` | `raisti` | `risþi` | 42 |
| `setti` | `siti` | `sati` | 29 |
| `þenna` | `þina` | `þansi` | 29 |
| `á` | `a` | `on` | 23 |
| `þenna` | `þina` | `þinsa` | 22 |
| `stein` | `stain` | `stan` | 22 |
| `þenna` | `þina` | `þonsi` | 21 |
| `gerði` | `kirþi` | `karþi` | 20 |
| `gera` | `kira` | `kiara` | 20 |
| `sonr` | `sunr` | `sun` | 18 |
| `brú` | `bru` | `bro` | 18 |
| `þenna` | `þina` | `þino` | 18 |
| `ept` | `ibt` | `aft` | 17 |
| `ok` | `auk` | `ak` | 17 |
| `eptir` | `ibtir` | `aftir` | 17 |
| `eptir` | `ibtir` | `iftR` | 15 |
| `þenna` | `þina` | `þana` | 15 |
| `á` | `a` | `o` | 15 |
| `sá` | `sa` | `saR` | 15 |
| `bónda` | `bunta` | `buanta` | 15 |
| `kuml` | `kuml` | `kubl` | 14 |
| `var` | `uar` | `uas` | 14 |
| `eptir` | `ibtir` | `iftir` | 13 |
| `fǫður` | `faþur` | `sin` | 12 |
| `þenna` | `þina` | `þasi` | 12 |
| `eptir` | `ibtir` | `abtiR` | 12 |
| `bónda` | `bunta` | `boanta` | 11 |
| `er` | `ir` | `is` | 11 |

## Selected golden test inscriptions

Sixteen well-read Viking Age inscriptions verified directly from `srd2014.zip` (4 explicitly tagged `långkvist*` plus `DR 42` and `U 778`, 5 tagged `kortkvist`, and 5 tagged `stavlösa` / `långkvist och stavlösa`):

| Signum | Rundata `Runtyper` | Period | Place |
| --- | --- | --- | --- |
| `DR 42` | (unspecified) | V Jelling | Jelling 2, Jelling sn |
| `U 778` | (unspecified) | V | Svinnegarns kyrka, Svinnegarns sn |
| `Sö 151` | långkvist och lönnrunor (kvistrunor) | V | Lövsund, Runtuna sn |
| `Sö 167` | långkvist och lönnrunor (kvistrunor) | V | Landshammar, Spelviks sn |
| `Sö 170` | långkvist och lönnrunor (kvistrunor) | V | Nälberga, Svärta sn |
| `N 61` | långkvist | V | Alstad, Hof sn |
| `Ög 136` | kortkvist | V 800-t | Röks kyrkogård, Röks sn |
| `Ög 38` | kortkvist | V 900-t | Boberg, Fornåsa sn |
| `Ög 8` | kortkvist | V | Västra Stenby kyrka, Kälvestenstenen, Västra Stenby sn |
| `N 29` | kortkvist | V andra hälften av 1000-t | Nørstebø, Lesja sn |
| `N 84` | kortkvist | V första hälften av 1000-t | Vang, Vang sn |
| `Hs 12` | stavlösa | V | Högs kyrka, Högs sn |
| `Hs 14` | stavlösa | V | Malsta, Backa by, Rogsta sn |
| `Hs 15` | stavlösa | V | Sunnå kvarndamm, Rogsta sn |
| `Sö 154` | långkvist och stavlösa | V | Skarpåker, Runtuna sn |
| `Sö 148` | långkvist och stavlösa | V | Innberga, Runtuna sn |
