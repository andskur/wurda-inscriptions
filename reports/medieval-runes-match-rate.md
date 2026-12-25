# Medieval Runes Match-Rate Evaluation

Measured with `wurda-alphabet` `e25427b` (`non.medieval-runes`, default Norwegian corpus-majority values `s=ᛌ`, `y=ᛦ`, `v=ᚢ`, `ð=ᚦ`, `e=ᛂ`, `g=ᚵ`, `d=ᛑ`, `p=ᛔ`, `o/ǫ=ᚮ`, `ø/œ=ᚯ`, `æ=ᛅ`, `a=ᛆ`) against clean, non-name, non-Latin FVN-aligned tokens in `inscriptions-medieval/`.

## Regional transliteration convention rule (from Rundata `bskr_rdm.pdf` pp. 4-5 and corpus check)

- **Norwegian convention** (`s=ᛌ`, `c=ᛋ`, `y=ᛦ`, `Y=ᚤ`, `o=ᚮ`, `ø=ᚯ`): `N`, `GR`, `IS`, `Or` (non-Maeshowe), `FR`, `Sh`, `IM`, `IR`, `Sc`, `E`.
- **Maeshowe convention** (Norwegian base with `ø=ᚮ`, `ô=ᚯ` swapped): `Or Barnes*`.
- **Standard medieval convention** (`s=ᛋ`, `c=ᛌ`, `y=ᚤ`, `R=ᛦ`, `o=ᚮ`, `ø=ᚯ`): `DR`, Sweden (`Vg`, `U`, `Sm`, `Ög`, `Sö`, `Öl`, `Vs`, `Vr`, `Nä`, `D`, `Bo`, etc.), continent.

## Match rates by region

| Region | Clean tokens | Exact primary match | Match in primary or alternatives |
| --- | ---: | ---: | ---: |
| Norway | 2188 | 1350 (61.7%) | 1528 (69.8%) |
| Denmark | 301 | 110 (36.5%) | 148 (49.2%) |
| Sweden | 491 | 185 (37.7%) | 272 (55.4%) |
| North Atlantic | 326 | 151 (46.3%) | 187 (57.4%) |

## Notes on East Norse vs West Norse normalisation

Rundata's `FVN` file normalises every inscription to strict Old West Norse (for example `stein`, `þenna`, `ǫnd`, `fǫður`, `reykr`). Danish (`DR`) and Swedish inscriptions reflect East Norse sound changes and spelling habits (monophthongised `sten`, unrounded `a` for `ǫ`, long-branch `ᛋ` for `s`, and `æ` for `e`), so exact primary match rates for Denmark and Sweden are lower than for Norway and the North Atlantic.

## Most frequent differences by region

### Norway

- 24x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛅᛁᛌᛏ` (in alts)
- 10x `mik`: predicted `ᛘᛁᚴ` vs carved `ᛘᛂᚴ`
- 7x `ok`: predicted `ᚮᚴ` vs carved `ᛆᚢᚴ`
- 6x `ok`: predicted `ᚮᚴ` vs carved `ᚮᚢᚴ`
- 6x `er`: predicted `ᛂᚱ` vs carved `ᛅᚱ` (in alts)
- 6x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛌᛏᛅᛁᚿ` (in alts)
- 6x `konu`: predicted `ᚴᚮᚿᚢ` vs carved `ᚴᚮᚿᚮ`
- 5x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚵᛂᚱᚦᛂ`
- 5x `fyrir`: predicted `ᚠᛦᚱᛁᚱ` vs carved `ᚠᛁᚱᛁᚱ`
- 4x `reit`: predicted `ᚱᛂᛁᛏ` vs carved `ᚱᛅᛁᛏ` (in alts)
- 4x `þessar`: predicted `ᚦᛂᛌᛆᚱ` vs carved `ᚦᛅᛌᛆᚱ` (in alts)
- 4x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛁᛌᛏ`
- 4x `vel`: predicted `ᚢᛂᛚ` vs carved `ᚢᛅᛚ` (in alts)
- 4x `er`: predicted `ᛂᚱ` vs carved `ᛂᛌ`
- 4x `hafa`: predicted `ᚼᛆᚠᛆ` vs carved `ᚼᛆᚢᛆ`

### Denmark

- 4x `magister`: predicted `ᛘᛆᚵᛁᛌᛏᛂᚱ` vs carved `ᛘᛆᚵᛁᛋᛏᛅᚱ` (in alts)
- 4x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛁᛋᛏ`
- 4x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚵᛁᛆᚱᚦᛂ`
- 3x `risti`: predicted `ᚱᛁᛌᛏᛁ` vs carved `ᚱᛁᛋᛏᛁ` (in alts)
- 3x `þat`: predicted `ᚦᛆᛏ` vs carved `ᚦᛅᛏ`
- 2x `fyrir`: predicted `ᚠᛦᚱᛁᚱ` vs carved `ᚠᚮᚱ`
- 2x `son`: predicted `ᛌᚮᚿ` vs carved `ᛋᚢᚿ`
- 2x `þann`: predicted `ᚦᛆᚿ` vs carved `ᚦᛅᚿ`
- 2x `er`: predicted `ᛂᚱ` vs carved `ᛅᚱ` (in alts)
- 2x `bein`: predicted `ᛒᛂᛁᚿ` vs carved `ᛒᛁᚿ`
- 2x `er`: predicted `ᛂᚱ` vs carved `ᛁᛋ`
- 2x `sonr`: predicted `ᛌᚮᚿᚱ` vs carved `ᛋᚢᚿ`
- 2x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛋᛏᛆᛁᚿ`
- 2x `hjó`: predicted `ᚼᛁᚮ` vs carved `ᛁᚮᚴ`
- 2x `hans`: predicted `ᚼᛆᚿᛌ` vs carved `ᚼᛆᚿᛋ` (in alts)

### Sweden

- 8x `hér`: predicted `ᚼᛂᚱ` vs carved `ᚼᛅᚱ` (in alts)
- 6x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛋᛏᛁᚿ`
- 6x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛋᛏᛂᚿ`
- 5x `sá`: predicted `ᛌᛆ` vs carved `ᛋᛆ` (in alts)
- 5x `hans`: predicted `ᚼᛆᚿᛌ` vs carved `ᚼᛆᚿᛋ` (in alts)
- 5x `sál`: predicted `ᛌᛆᛚ` vs carved `ᛋᛁᛆᛚ`
- 5x `sinn`: predicted `ᛌᛁᚿ` vs carved `ᛋᛁᚿ` (in alts)
- 4x `liggr`: predicted `ᛚᛁᚵᚱ` vs carved `ᛚᛁᚵᛅᚱ`
- 4x `lét`: predicted `ᛚᛂᛏ` vs carved `ᛚᛅᛏ` (in alts)
- 3x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚴᛅᚱᚦᛂ`
- 3x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚴᛅᚱᚦᛁ` (in alts)
- 3x `dyrr`: predicted `ᛑᛦᚱ` vs carved `ᛏᛦᚱ` (in alts)
- 3x `risti`: predicted `ᚱᛁᛌᛏᛁ` vs carved `ᚱᛁᛋᛏᛁ` (in alts)
- 3x `skrifaði`: predicted `ᛌᚴᚱᛁᚠᛆᚦᛁ` vs carved `ᛋᚴᚱᛂᚠ`
- 3x `son`: predicted `ᛌᚮᚿ` vs carved `ᛋᚢᚿ`

### North Atlantic

- 12x `sonr`: predicted `ᛌᚮᚿᚱ` vs carved `ᛌᚮᚿ`
- 11x `hvílir`: predicted `ᚼᚢᛁᛚᛁᚱ` vs carved `ᚼᚢᛁᛚᛂᚱ`
- 10x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛅᛁᛌᛏ` (in alts)
- 4x `er`: predicted `ᛂᚱ` vs carved `ᛁᚱ`
- 3x `hér`: predicted `ᚼᛂᚱ` vs carved `ᚼᛁᛂᚱ`
- 3x `fyrir`: predicted `ᚠᛦᚱᛁᚱ` vs carved `ᚠᛁᚱᛁᚱ`
- 3x `þeir`: predicted `ᚦᛂᛁᚱ` vs carved `ᚦᛅᛁᚱ` (in alts)
- 3x `váru`: predicted `ᚢᛆᚱᚢ` vs carved `ᚢᚯᚱᚮ`
- 2x `ok`: predicted `ᚮᚴ` vs carved `ᚤᚴ`
- 2x `sonr`: predicted `ᛌᚮᚿᚱ` vs carved `ᛌᚢᚿᚱ`
- 2x `prestr`: predicted `ᛔᚱᛂᛌᛏᚱ` vs carved `ᛒᚱᛁᛌᛏ`
- 2x `hvílir`: predicted `ᚼᚢᛁᛚᛁᚱ` vs carved `ᚼᚢᛁᛏᛂᚱ`
- 2x `bið`: predicted `ᛒᛁᚦ` vs carved `ᛒᛁᛑ`
- 2x `þessar`: predicted `ᚦᛂᛌᛆᚱ` vs carved `ᚦᛁᛌᛆᚱ`
- 2x `þessar`: predicted `ᚦᛂᛌᛆᚱ` vs carved `ᚦᛅᛌᛆᚱ` (in alts)
