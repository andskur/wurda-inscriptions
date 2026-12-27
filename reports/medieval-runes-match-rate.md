# Medieval Runes Match-Rate Evaluation

Measured with `wurda-alphabet` `e25427b` (`non.medieval-runes`, default Norwegian corpus-majority values `s=ᛌ`, `y=ᛦ`, `v=ᚢ`, `ð=ᚦ`, `e=ᛂ`, `g=ᚵ`, `d=ᛑ`, `p=ᛔ`, `o/ǫ=ᚮ`, `ø/œ=ᚯ`, `æ=ᛅ`, `a=ᛆ`) against clean, non-name, non-Latin FVN-aligned tokens in `inscriptions-medieval/`.

## Regional transliteration convention rule (from Rundata `bskr_rdm.pdf` pp. 4-5 and corpus check)

- **Norwegian convention** (`s=ᛌ`, `c=ᛋ`, `y=ᛦ`, `Y=ᚤ`, `o=ᚮ`, `ø=ᚯ`): `N`, `GR`, `IS`, `Or` (non-Maeshowe). Also applied to `FR`, `Sh`, `IM`, `IR`, `Sc`, and `E` for consistency with the engine; Rundata does not specify whether Norwegian or Danish/Swedish shapes were used for `s`/`y` in those six prefixes (and `IR` has 0 medieval records), so the engine adds a note under the runes.
- **Maeshowe convention** (`Or Barnes*`): `o=ᚮ` as elsewhere, `ô=ᚯ`, and `ø` is a three-stroke form of `ᚯ` (`bskr_rdm.pdf` pp. 3 and 5, read as images; drawn as `ᚯ` because Unicode has no separate sign for it, with a note under the runes).
- **Standard medieval convention** (`s=ᛋ`, `c=ᛌ`, `y=ᚤ`, `R=ᛦ`, `o=ᚮ`, `ø=ᚯ`): `DR`, Sweden (`Vg`, `U`, `Sm`, `Ög`, `Sö`, `Öl`, `Vs`, `Vr`, `Nä`, `D`, `Bo`, etc.), continent.

## Match rates by region

| Region | Clean tokens | Exact primary match | Match in primary or alternatives |
| --- | ---: | ---: | ---: |
| Norway | 1968 | 1238 (62.9%) | 1405 (71.4%) |
| Denmark | 273 | 104 (38.1%) | 136 (49.8%) |
| Sweden | 431 | 172 (39.9%) | 252 (58.5%) |
| North Atlantic | 299 | 141 (47.2%) | 173 (57.9%) |

## Notes on East Norse vs West Norse normalisation

Rundata's `FVN` file normalises every inscription to strict Old West Norse (for example `stein`, `þenna`, `ǫnd`, `fǫður`, `reykr`). Danish (`DR`) and Swedish inscriptions reflect East Norse sound changes and spelling habits (monophthongised `sten`, unrounded `a` for `ǫ`, long-branch `ᛋ` for `s`, and `æ` for `e`), so exact primary match rates for Denmark and Sweden are lower than for Norway and the North Atlantic.

## Most frequent differences by region

### Norway

- 23x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛅᛁᛌᛏ` (in alts)
- 9x `mik`: predicted `ᛘᛁᚴ` vs carved `ᛘᛂᚴ`
- 7x `ok`: predicted `ᚮᚴ` vs carved `ᛆᚢᚴ`
- 6x `ok`: predicted `ᚮᚴ` vs carved `ᚮᚢᚴ`
- 6x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛌᛏᛅᛁᚿ` (in alts)
- 6x `konu`: predicted `ᚴᚮᚿᚢ` vs carved `ᚴᚮᚿᚮ`
- 5x `er`: predicted `ᛂᚱ` vs carved `ᛅᚱ` (in alts)
- 5x `fyrir`: predicted `ᚠᛦᚱᛁᚱ` vs carved `ᚠᛁᚱᛁᚱ`
- 4x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚵᛂᚱᚦᛂ`
- 4x `reit`: predicted `ᚱᛂᛁᛏ` vs carved `ᚱᛅᛁᛏ` (in alts)
- 4x `þessar`: predicted `ᚦᛂᛌᛆᚱ` vs carved `ᚦᛅᛌᛆᚱ` (in alts)
- 4x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛁᛌᛏ`
- 4x `hafa`: predicted `ᚼᛆᚠᛆ` vs carved `ᚼᛆᚢᛆ`
- 3x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚴᛂᚱᚦᛂ`
- 3x `þessar`: predicted `ᚦᛂᛌᛆᚱ` vs carved `ᚦᛂᛌᛌᛆᚱ`

### Denmark

- 4x `magister`: predicted `ᛘᛆᚵᛁᛌᛏᛂᚱ` vs carved `ᛘᛆᚵᛁᛋᛏᛅᚱ` (in alts)
- 4x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚵᛁᛆᚱᚦᛂ`
- 3x `risti`: predicted `ᚱᛁᛌᛏᛁ` vs carved `ᚱᛁᛋᛏᛁ` (in alts)
- 3x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛁᛋᛏ`
- 3x `þat`: predicted `ᚦᛆᛏ` vs carved `ᚦᛅᛏ`
- 2x `fyrir`: predicted `ᚠᛦᚱᛁᚱ` vs carved `ᚠᚮᚱ`
- 2x `son`: predicted `ᛌᚮᚿ` vs carved `ᛋᚢᚿ`
- 2x `þann`: predicted `ᚦᛆᚿ` vs carved `ᚦᛅᚿ`
- 2x `er`: predicted `ᛂᚱ` vs carved `ᛅᚱ` (in alts)
- 2x `bein`: predicted `ᛒᛂᛁᚿ` vs carved `ᛒᛁᚿ`
- 2x `er`: predicted `ᛂᚱ` vs carved `ᛁᛋ`
- 2x `sonr`: predicted `ᛌᚮᚿᚱ` vs carved `ᛋᚢᚿ`
- 2x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛋᛏᛆᛁᚿ`
- 2x `er`: predicted `ᛂᚱ` vs carved `ᚦᛅᚱ`
- 2x `rauðan`: predicted `ᚱᛆᚢᚦᛆᚿ` vs carved `ᚱᚮᚦᛅᚿ`

### Sweden

- 8x `hér`: predicted `ᚼᛂᚱ` vs carved `ᚼᛅᚱ` (in alts)
- 5x `sá`: predicted `ᛌᛆ` vs carved `ᛋᛆ` (in alts)
- 5x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛋᛏᛂᚿ`
- 5x `sinn`: predicted `ᛌᛁᚿ` vs carved `ᛋᛁᚿ` (in alts)
- 4x `sál`: predicted `ᛌᛆᛚ` vs carved `ᛋᛁᛆᛚ`
- 4x `stein`: predicted `ᛌᛏᛂᛁᚿ` vs carved `ᛋᛏᛁᚿ`
- 4x `hans`: predicted `ᚼᛆᚿᛌ` vs carved `ᚼᛆᚿᛋ` (in alts)
- 4x `lét`: predicted `ᛚᛂᛏ` vs carved `ᛚᛅᛏ` (in alts)
- 3x `dyrr`: predicted `ᛑᛦᚱ` vs carved `ᛏᛦᚱ` (in alts)
- 3x `liggr`: predicted `ᛚᛁᚵᚱ` vs carved `ᛚᛁᚵᛅᚱ`
- 3x `risti`: predicted `ᚱᛁᛌᛏᛁ` vs carved `ᚱᛁᛋᛏᛁ` (in alts)
- 3x `skrifaði`: predicted `ᛌᚴᚱᛁᚠᛆᚦᛁ` vs carved `ᛋᚴᚱᛂᚠ`
- 2x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚴᛅᚱᚦᛂ`
- 2x `mik`: predicted `ᛘᛁᚴ` vs carved `ᛘᚴᚼ`
- 2x `gerði`: predicted `ᚵᛂᚱᚦᛁ` vs carved `ᚴᛅᚱᚦᛁ` (in alts)

### North Atlantic

- 11x `sonr`: predicted `ᛌᚮᚿᚱ` vs carved `ᛌᚮᚿ`
- 10x `reist`: predicted `ᚱᛂᛁᛌᛏ` vs carved `ᚱᛅᛁᛌᛏ` (in alts)
- 9x `hvílir`: predicted `ᚼᚢᛁᛚᛁᚱ` vs carved `ᚼᚢᛁᛚᛂᚱ`
- 4x `er`: predicted `ᛂᚱ` vs carved `ᛁᚱ`
- 3x `fyrir`: predicted `ᚠᛦᚱᛁᚱ` vs carved `ᚠᛁᚱᛁᚱ`
- 3x `þeir`: predicted `ᚦᛂᛁᚱ` vs carved `ᚦᛅᛁᚱ` (in alts)
- 3x `váru`: predicted `ᚢᛆᚱᚢ` vs carved `ᚢᚯᚱᚮ`
- 2x `ok`: predicted `ᚮᚴ` vs carved `ᚤᚴ`
- 2x `prestr`: predicted `ᛔᚱᛂᛌᛏᚱ` vs carved `ᛒᚱᛁᛌᛏ`
- 2x `hér`: predicted `ᚼᛂᚱ` vs carved `ᚼᛁᛂᚱ`
- 2x `hvílir`: predicted `ᚼᚢᛁᛚᛁᚱ` vs carved `ᚼᚢᛁᛏᛂᚱ`
- 2x `bið`: predicted `ᛒᛁᚦ` vs carved `ᛒᛁᛑ`
- 2x `heldr`: predicted `ᚼᛂᛚᛑᚱ` vs carved `ᚼᛅᛚᛏᚱ` (in alts)
- 1x `vreit`: predicted `ᚢᚱᛂᛁᛏ` vs carved `ᚢᚱᛆᛁᛏ`
- 1x `rúnar`: predicted `ᚱᚢᚿᛆᚱ` vs carved `ᚱᚢᚿᚱ`
