# Inscription Linking Report

Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),
<https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas>.

## Inputs

- Corpus source: Rundata 3.1 (`srd2014.zip`, SHA-256 `7ca23e9ef9355581bacb7dcffe00bf19bbfd67c1f4d4225291b1f0c1f5c3ed2b`)
- Lexicon release: `2026.10.01-1` (Wiktionary dump `2026-10-01`)
- `wurda` CLI version used: `0.1.1`
- Unstarred runic `gmq-pro` descendant nodes inspected: 138
- Distinct entries with strict Elder Futhark forms: 82

## Counts

- Inscriptions: 278
- Tokens: 887
- Accepted `sources_agree` links: 182
  - `direct`: 163
  - `compound`: 19
- Distinct attested entries: 75
- Proposed links (excluded from packs): 116
  - transitional-rune Wiktionary matches: 33
  - `wurda analyse`: 46
  - `wurda read`: 32
  - near-match / compound guess: 5
- Unlinked tokens: 615
  - `futhark_row`: 1
  - `lacuna`: 149
  - `latin_script`: 11
  - `no_entry`: 442
  - `uncertain_reading`: 12

## Spotlight accepted links

### `gem-pro/harjaz-1` (2 hit(s))

| Signum | Raw | Matched form | Kind |
| --- | --- | --- | --- |
| Bo KJ73 | `swabaharjaz` | `swabaharjaz` | compound |
| DR 207 | `harja` | `harja` | direct |

### `gem-pro/swebaharjaz-1` (1 hit(s))

| Signum | Raw | Matched form | Kind |
| --- | --- | --- | --- |
| Bo KJ73 | `swabaharjaz` | `swabaharjaz` | direct |

### `gem-pro/erlaz-1` (10 hit(s))

| Signum | Raw | Matched form | Kind |
| --- | --- | --- | --- |
| DR 196 | `e^rila^z` | `erilaz` | direct |
| DR 261 | `erilaz` | `erilaz` | direct |
| DR 261 | `erilaz` | `erilaz` | direct |
| DR IK241,1 | `|^erilaz` | `erilaz` | direct |
| DR IK241,2 | `|^erilaz` | `erilaz` | direct |
| N KJ16 | `^e^rila^z` | `erilaz` | direct |
| N KJ56 | `irilaz` | `irilaz` | direct |
| N KJ69 | `irilaz` | `irilaz` | direct |
| N KJ71 | `irilaz` | `irilaz` | direct |
| Vr 1 | `e^rilaz` | `erilaz` | direct |

### `gem-pro/alu-1` (22 hit(s))

| Signum | Raw | Matched form | Kind |
| --- | --- | --- | --- |
| DR 261 | `alu` | `alu` | direct |
| DR EM85;123 | `alu` | `alu` | direct |
| DR IK135 | `alu` | `alu` | direct |
| DR IK149,1 | `alu` | `alu` | direct |
| DR IK166 | `alu` | `alu` | direct |
| DR IK300 | `alu` | `alu` | direct |
| DR IK43 | `alu` | `alu` | direct |
| DR IK58 | `al(u)` | `alu` | direct |
| DR IK58 | `al(u)` | `alu` | direct |
| DR IK591 | `alu` | `alu` | direct |
| DR IK649 | `alu` | `alu` | direct |
| DR IK78 | `alu` | `alu` | direct |
| DR IK97 | `alu` | `alu` | direct |
| DR MS1995;341 | `alu` | `alu` | direct |
| G 205 | `alu` | `alu` | direct |
| N IK24 | `alu` | `alu` | direct |
| N KJ29B | `^a(l)u` | `alu` | direct |
| N KJ40 | `Alu` | `alu` | direct |
| N KJ40 | `Alu` | `alu` | direct |
| N KJ48 | `alu` | `alu` | direct |
| N KJ57 | `alu` | `alu` | direct |
| Vg 134 | `alu` | `alu` | direct |

## Unlinked lexical tokens (`no_entry`)

| Signum | Raw | Normalised |
| --- | --- | --- |
| Bo KJ47 | `ssigaduz` | `ssigaduz` |
| Bo KJ47 | `igaduz` | `igaduz` |
| Bo KJ61 | `þrawijan` | `þrawijan` |
| Bo KJ73 | `hra(z)az/hra(þ)az` | `hrazaz` |
| DR 12 | `holtijaz` | `holtijaz` |
| DR 13 | `[lua]` | `lua` |
| DR 195 | `bera` | `bera` |
| DR 196 | `asugisalas` | `asugisalas` |
| DR 196 | `m^uh^a` | `muha` |
| DR 196 | `g^ag^ag^a` | `gagaga` |
| DR 196 | `g^ah^e` | `gahe` |
| DR 196 | `lija` | `lija` |
| DR 196 | `hagala` | `hagala` |
| DR 196 | `wiju` | `wiju` |
| DR 205 | `ha` | `ha` |
| DR 205 | `iala` | `iala` |
| DR 206 | `talijo` | `talijo` |
| DR 206 | `gisaioj` | `gisaioj` |
| DR 206 | `hleuno` | `hleuno` |
| DR 206 | `regu` | `regu` |
| DR 208 | `aadagas(u)` | `aadagasu` |
| DR 208 | `laasauwija` | `laasauwija` |
| DR 232 | `hariso` | `hariso` |
| DR 261 | `wilagaz` | `wilagaz` |
| DR 261 | `hateka` | `hateka` |
| DR 261 | `sawilagaz` | `sawilagaz` |
| DR 261 | `hateka` | `hateka` |
| DR 357 | `niuhAborumz` | `niuhaborumz` |
| DR 357 | `niuhagestumz` | `niuhagestumz` |
| DR 357 | `runono` | `runono` |
| DR 357 | `runono` | `runono` |
| DR 357 | `ginoronoz` | `ginoronoz` |
| DR 357 | `we(l)Aduds|` | `weladuds` |
| DR 358 | `[(h)AþuwolAfA]` | `haþuwolafa` |
| DR 358 | `[sAte]` | `sate` |
| DR 358 | `[fff]` | `fff` |
| DR 358 | `(h)AþuwolAfA]` | `haþuwolafa` |
| DR 358 | `sAte]` | `sate` |
| DR 358 | `[fff]` | `fff` |
| DR 359 | `runAz` | `runaz` |
| DR 360 | `hAidz` | `haidz` |
| DR 360 | `ronu` | `ronu` |
| DR 360 | `fAlAhAk` | `falahak` |
| DR 360 | `g¶inArunAz` | `ginarunaz` |
| DR 360 | `utiAz` | `utiaz` |
| DR 360 | `welAdAude` | `weladaude` |
| DR 360 | `sAz` | `saz` |
| DR 7 | `waje^` | `waje` |
| DR 7 | `o` | `o` |
| DR 7 | `wlþuþewaz` | `wlþuþewaz` |
| DR 8 | `a(n)sgzh` | `ansgzh` |
| DR AUD1994;266 | `lua` | `lua` |
| DR AUD1995;275 | `h^arkil(a)z` | `harkilaz` |
| DR AUD1995;275 | `ahti` | `ahti` |
| DR AUD1997;259 | `rawsijo` | `rawsijo` |
| DR EM85;123 | `alugod` | `alugod` |
| DR EM85;123 | `god` | `god` |
| DR EM85;128A | `unwod(z)` | `unwodz` |
| DR EM85;160 | `futis` | `futis` |
| DR EM85;161 | `t(m)/t(M)` | `tm` |
| DR IK101 | `foslau` | `foslau` |
| DR IK105 | `salu` | `salu` |
| DR IK105 | `salu` | `salu` |
| DR IK11 | `(e)h^e` | `ehe` |
| DR IK11 | `akaz` | `akaz` |
| DR IK110 | `fuþarkgw` | `fuþarkgw` |
| DR IK110 | `hgela` | `hgela` |
| DR IK110 | `a` | `a` |
| DR IK129,2 | `lae:t÷ozrï` | `laetozrï` |
| DR IK129,2 | `l(ï)ïaþzet` | `lïïaþzet` |
| DR IK13,1 | `lauz` | `lauz` |
| DR IK13,1 | `owa` | `owa` |
| DR IK13,1 | `zlut` | `zlut` |
| DR IK13,1 | `eaþl` | `eaþl` |
| DR IK13,1 | `(h)^(a)uz` | `hauz` |
| DR IK13,1 | `goþ` | `goþ` |
| DR IK13,1 | `a` | `a` |
| DR IK13,1 | `z` | `z` |
| DR IK13,1 | `lute` | `lute` |
| DR IK13,1 | `a` | `a` |
| DR IK13,1 | `þl` | `þl` |
| DR IK13,2 | `owa` | `owa` |
| DR IK13,2 | `zlut` | `zlut` |
| DR IK13,2 | `eaþl` | `eaþl` |
| DR IK13,2 | `goþ` | `goþ` |
| DR IK13,2 | `a` | `a` |
| DR IK13,2 | `z` | `z` |
| DR IK13,2 | `lute` | `lute` |
| DR IK13,2 | `a` | `a` |
| DR IK13,2 | `þl` | `þl` |
| DR IK13,3 | `l(a)uz` | `lauz` |
| DR IK13,3 | `owa` | `owa` |
| DR IK13,3 | `(h)^(a)uz` | `hauz` |
| DR IK13,3 | `goþ` | `goþ` |
| DR IK13,3 | `a` | `a` |
| DR IK140 | `þrtgþ` | `þrtgþ` |
| DR IK140 | `h^agela` | `hagela` |
| DR IK140 | `a` | `a` |
| DR IK140 | `asulo` | `asulo` |
| DR IK142 | `awiri` | `awiri` |
| DR IK142 | `(z)ahs(w)ia` | `zahswia` |
| DR IK149,1 | `g^ak^az` | `gakaz` |
| DR IK152 | `ota` | `ota` |
| DR IK153,1 | `fuþr` | `fuþr` |
| DR IK158 | `(a)uauu` | `auauu` |
| DR IK161 | `auja` | `auja` |
| DR IK161 | `alawin` | `alawin` |
| DR IK161 | `auja` | `auja` |
| DR IK161 | `alawin` | `alawin` |
| DR IK161 | `auja` | `auja` |
| DR IK161 | `alawin` | `alawin` |
| DR IK161 | `jalawid` | `jalawid` |
| DR IK162,1 | `lizaiwui` | `lizaiwui` |
| DR IK162,1 | `ildaituha` | `ildaituha` |
| DR IK162,2 | `lizaiwui` | `lizaiwui` |
| DR IK162,2 | `ildaituha` | `ildaituha` |
| DR IK163 | `lþu` | `lþu` |
| DR IK184 | `heldaz` | `heldaz` |
| DR IK185 | `ota` | `ota` |
| DR IK197 | `jk` | `jk` |
| DR IK199 | `tlu` | `tlu` |
| DR IK215 | `g` | `g` |
| DR IK215 | `t` | `t` |
| DR IK225 | `uiþuluhng` | `uiþuluhng` |
| DR IK225 | `uoiwhug` | `uoiwhug` |
| DR IK229 | `[lkaz]` | `lkaz` |
| DR IK237 | `[tþad` | `tþad` |
| DR IK238 | `ul` | `ul` |
| DR IK241,1 | `(u)uilald` | `uuilald` |
| DR IK241,1 | `uuigaz` | `uuigaz` |
| DR IK241,1 | `e^erilaz` | `eerilaz` |
| DR IK241,1 | `(h)uila(l)du` | `huilaldu` |
| DR IK241,1 | `uigaz` | `uigaz` |
| DR IK241,1 | `e^|` | `e` |
| DR IK241,2 | `(u)uilald` | `uuilald` |
| DR IK241,2 | `uuigaz` | `uuigaz` |
| DR IK241,2 | `e^erilaz` | `eerilaz` |
| DR IK241,2 | `(h)uila(l)du` | `huilaldu` |
| DR IK241,2 | `uigaz` | `uigaz` |
| DR IK241,2 | `e^|` | `e` |
| DR IK249 | `tbllll` | `tbllll` |
| DR IK25 | `ll` | `ll` |
| DR IK255 | `lalgwu` | `lalgwu` |
| DR IK26 | `tanulu` | `tanulu` |
| DR IK289 | `iual(u)` | `iualu` |
| DR IK291 | `ea` | `ea` |
| DR IK298 | `(l)akz` | `lakz` |
| DR IK299 | `oa` | `oa` |
| DR IK299 | `se(j)s(z)ul` | `sejszul` |
| DR IK299 | `aualhz` | `aualhz` |
| DR IK300 | `ho·z` | `hoz` |
| DR IK300 | `all` | `all` |
| DR IK300 | `hoz` | `hoz` |
| DR IK300 | `huu` | `huu` |
| DR IK300 | `uilt` | `uilt` |
| DR IK301 | `(l)kaz` | `lkaz` |
| DR IK312,1 | `a^luþa` | `aluþa` |
| DR IK312,1 | `þit` | `þit` |
| DR IK312,1 | `huilalda^|` | `huilalda` |
| DR IK312,1 | `|^aï` | `aï` |
| DR IK312,1 | `uiu` | `uiu` |
| DR IK312,1 | `u(e)a` | `uea` |
| DR IK312,1 | `aþa^l` | `aþal` |
| DR IK312,2 | `a^luþa` | `aluþa` |
| DR IK312,2 | `þit` | `þit` |
| DR IK312,2 | `huilalda^|` | `huilalda` |
| DR IK312,2 | `|^aï` | `aï` |
| DR IK312,2 | `uiu` | `uiu` |
| DR IK312,2 | `u(e)a` | `uea` |
| DR IK312,2 | `aþa^l` | `aþal` |
| DR IK330 | `(l)kaz` | `lkaz` |
| DR IK340 | `fakaz` | `fakaz` |
| DR IK340 | `f` | `f` |
| DR IK353 | `lþdllu` | `lþdllu` |
| DR IK353 | `uldaul` | `uldaul` |
| DR IK365,4 | `ee^lil` | `eelil` |
| DR IK373 | `tu` | `tu` |
| DR IK373 | `llul` | `llul` |
| DR IK375 | `ktilaz` | `ktilaz` |
| DR IK392 | `(f)uþar` | `fuþar` |
| DR IK41,1 | `tika` | `tika` |
| DR IK41,2 | `tika` | `tika` |
| DR IK42 | `frohila` | `frohila` |
| DR IK43 | `niujil` | `niujil` |
| DR IK51,2 | `undz` | `undz` |
| DR IK51,3 | `undz` | `undz` |
| DR IK55 | `ota` | `ota` |
| DR IK578 | `ota` | `ota` |
| DR IK58 | `ho(u)az` | `houaz` |
| DR IK58 | `houaz` | `houaz` |
| DR IK58 | `aa` | `aa` |
| DR IK58 | `duaaalii(a)` | `duaaaliia` |
| DR IK585 | `a(u)þr(k)(f)` | `auþrkf` |
| DR IK591 | `sima(þ)ina` | `simaþina` |
| DR IK61 | `la` | `la` |
| DR IK625 | `uþlll` | `uþlll` |
| DR IK649 | `a` | `a` |
| DR IK649 | `l` | `l` |
| DR IK70 | `fahide` | `fahide` |
| DR IK70 | `þmh(l)(s)iiaeiaugrs(þ)nbkeiaz` | `þmhlsiiaeiaugrsþnbkeiaz` |
| DR IK75,1 | `t` | `t` |
| DR IK75,1 | `e` | `e` |
| DR IK75,1 | `d` | `d` |
| DR IK75,1 | `o` | `o` |
| DR IK75,1 | `luz` | `luz` |
| DR IK75,2 | `t` | `t` |
| DR IK75,2 | `e` | `e` |
| DR IK75,2 | `d` | `d` |
| DR IK75,2 | `o` | `o` |
| DR IK75,2 | `luz` | `luz` |
| DR IK75,3 | `t` | `t` |
| DR IK75,3 | `e` | `e` |
| DR IK75,3 | `d` | `d` |
| DR IK75,3 | `o` | `o` |
| DR IK75,3 | `luz` | `luz` |
| DR IK91 | `(g)ui` | `gui` |
| DR IK94,1 | `lït` | `lït` |
| DR IK94,2 | `lït` | `lït` |
| DR IK98 | `hariuha` | `hariuha` |
| DR IK98 | `haitika` | `haitika` |
| DR IK98 | `farauisa` | `farauisa` |
| DR IK98 | `auja` | `auja` |
| DR MS1995;322 | `talgida` | `talgida` |
| DR MS1995;334B | `wagnijo` | `wagnijo` |
| DR MS1995;335A | `wagnijo` | `wagnijo` |
| DR MS1995;335B | `wagnijo` | `wagnijo` |
| DR MS1995;336C | `laguþewa` | `laguþewa` |
| DR MS1995;337 | `fir(h)a/fir(u)a` | `firha` |
| DR MS1995;338 | `gauþz` | `gauþz` |
| DR MS1995;339 | `fra` | `fra` |
| DR MS1995;341 | `wagagastiz` | `wagagastiz` |
| DR MS1995;341 | `sikijaz` | `sikijaz` |
| DR MS1995;341 | `aiþalataz` | `aiþalataz` |
| DR MS1995;344 | `la` | `la` |
| DR NOR2003;5 | `balika` | `balika` |
| G 143 | `ee^lil` | `eelil` |
| G 204 | `ee^lil` | `eelil` |
| G 251 | `ee^lil` | `eelil` |
| G 269 | `gaois/sioag` | `gaois` |
| G 287 | `ee^lil` | `eelil` |
| G 361 | `þu(n)u(r)þurus` | `þunurþurus` |
| G 45 | `ee^lil` | `eelil` |
| G 85 | `ee^lil` | `eelil` |
| G 88 | `su(e)us` | `sueus` |
| G 89 | `ee^lil` | `eelil` |
| G 98 | `mk` | `mk` |
| G 98 | `mrla` | `mrla` |
| G 98 | `wrta(a)` | `wrtaa` |
| G 98 | `mk` | `mk` |
| G 98 | `mrla` | `mrla` |
| G 98 | `wrta(a)` | `wrtaa` |
| N 450 | `siklis` | `siklis` |
| N 450 | `nA` | `na` |
| N 450 | `hli` | `hli` |
| N IK1 | `aie` | `aie` |
| N IK1 | `i(r)(i)(o)d` | `iriod` |
| N IK1 | `uhliafl` | `uhliafl` |
| N IK1 | `h(a^h^a)` | `haha` |
| N IK1 | `(l)(i)d` | `lid` |
| N IK1 | `tiade` | `tiade` |
| N IK1 | `eli` | `eli` |
| N IK1 | `(a)i(g)a` | `aiga` |
| N IK1 | `tah(e)` | `tahe` |
| N IK177 | `nl` | `nl` |
| N IK177 | `aelwao` | `aelwao` |
| N IK214 | `tg` | `tg` |
| N IK231 | `d` | `d` |
| N IK231 | `lliii` | `lliii` |
| N IK244 | `u^duuz/h^duuzi` | `uduuz` |
| N IK331 | `tau` | `tau` |
| N IK331 | `liiu` | `liiu` |
| N KJ101 | `(m)in` | `min` |
| N KJ101 | `wArb` | `warb` |
| N KJ101 | `nAseu` | `naseu` |
| N KJ101 | `wilR` | `wilz` |
| N KJ101 | `mAde` | `made` |
| N KJ101 | `þAim` | `þaim` |
| N KJ101 | `bormoþA` | `bormoþa` |
| N KJ101 | `huni` | `huni` |
| N KJ101 | `huwAR` | `huwaz` |
| N KJ101 | `ob` | `ob` |
| N KJ101 | `kam` | `kam` |
| N KJ101 | `hAr(i)(e)` | `harie` |
| N KJ101 | `a` | `a` |
| N KJ101 | `gotnA` | `gotna` |
| N KJ101 | `fiskR` | `fiskz` |
| N KJ101 | `oR` | `oz` |
| N KJ101 | `(f)(i)(r)(n)Auim` | `firnauim` |
| N KJ101 | `su(w)(i)made` | `suwimade` |
| N KJ101 | `fok(i)` | `foki` |
| N KJ101 | `af` | `af` |
| N KJ101 | `land(e)` | `lande` |
| N KJ101 | `is` | `is` |
| N KJ101 | `(u)(r)(k)(i)` | `urki` |
| N KJ101 | `s` | `s` |
| N KJ101 | `solu` | `solu` |
| N KJ101 | `sot` | `sot` |
| N KJ101 | `ukni` | `ukni` |
| N KJ101 | `sAkse` | `sakse` |
| N KJ101 | `skorin` | `skorin` |
| N KJ101 | `maR` | `maz` |
| N KJ101 | `nAkdan` | `nakdan` |
| N KJ101 | `is` | `is` |
| N KJ101 | `n(A)` | `na` |
| N KJ101 | `wrinR` | `wrinz` |
| N KJ101 | `wiltiR` | `wiltiz` |
| N KJ15 | `þiz(i)` | `þizi` |
| N KJ17 | `iaz` | `iaz` |
| N KJ17 | `AA|` | `aa` |
| N KJ17 | `|Arb'e` | `arbe` |
| N KJ17 | `wh'w^` | `whw` |
| N KJ17 | `ult(i)` | `ulti` |
| N KJ17 | `wk` | `wk` |
| N KJ17 | `hu` | `hu` |
| N KJ17 | `Al'klz` | `alklz` |
| N KJ17A | `wiwio` | `wiwio` |
| N KJ29B | `uh(a^` | `uha` |
| N KJ29B | `^a)ure^` | `aure` |
| N KJ29B | `uk^uinu` | `ukuinu` |
| N KJ29B | `aik^ud^` | `aikud` |
| N KJ29B | `^þinu` | `þinu` |
| N KJ29B | `ui` | `ui` |
| N KJ29B | `uea^` | `uea` |
| N KJ29B | `þak^` | `þak` |
| N KJ29B | `^uiu` | `uiu` |
| N KJ29B | `hnf` | `hnf` |
| N KJ29B | `þit` | `þit` |
| N KJ29B | `au^ke^` | `auke` |
| N KJ29B | `ui` | `ui` |
| N KJ31 | `raunija(z)` | `raunijaz` |
| N KJ37 | `f` | `f` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ38 | `l` | `l` |
| N KJ40 | `mAz` | `maz` |
| N KJ40 | `mA` | `ma` |
| N KJ40 | `unA` | `una` |
| N KJ40 | `na` | `na` |
| N KJ40 | `nanA` | `nana` |
| N KJ49 | `aluko` | `aluko` |
| N KJ49B | `tor¶wite` | `torwite` |
| N KJ50 | `wate` | `wate` |
| N KJ50 | `h^ah^a` | `haha` |
| N KJ51 | `e^` | `e` |
| N KJ51 | `^a` | `a` |
| N KJ51B | `ea` | `ea` |
| N KJ55 | `godagas` | `godagas` |
| N KJ55B | `[uulf¶þalfï]` | `uulfþalfï` |
| N KJ55D | `eaïu` | `eaïu` |
| N KJ56 | `wiwila` | `wiwila` |
| N KJ58 | `hiwigaz` | `hiwigaz` |
| N KJ58 | `saralu` | `saralu` |
| N KJ58 | `winaz` | `winaz` |
| N KJ60 | `flagdafaikinaz` | `flagdafaikinaz` |
| N KJ64 | `þirbij(a)z` | `þirbijaz` |
| N KJ68 | `rhoAl(t)z` | `rhoaltz` |
| N KJ69 | `wagigaz` | `wagigaz` |
| N KJ69 | `agilamudon` | `agilamudon` |
| N KJ71 | `h^rozez` | `hrozez` |
| N KJ71 | `azina` | `azina` |
| N KJ71 | `alai(f^u)` | `alaifu` |
| N KJ71 | `dz` | `dz` |
| N KJ71 | `rmþï` | `rmþï` |
| N KJ72 | `wiwaz` | `wiwaz` |
| N KJ72 | `woduri¶de` | `woduride` |
| N KJ72 | `witad^ah^alaiban` | `witadahalaiban` |
| N KJ72 | `woduride` | `woduride` |
| N KJ72 | `|a(r)jostez` | `arjostez` |
| N KJ72 | `woduride` | `woduride` |
| N KJ72 | `sijostez` | `sijostez` |
| N KJ74 | `iuþingaz` | `iuþingaz` |
| N KJ74 | `unnam` | `unnam` |
| N KJ75 | `hagustadaz` | `hagustadaz` |
| N KJ75 | `h^(l)aaiwido` | `hlaaiwido` |
| N KJ76 | `birgñgu` | `birgŋgu` |
| N KJ76 | `(b)(o)r(o)` | `boro` |
| N KJ76 | `liubu` | `liubu` |
| N KJ76 | `wage` | `wage` |
| N KJ78 | `hnab^(u)das` | `hnabudas` |
| N KJ79 | `waruz` | `waruz` |
| N KJ81 | `igijon` | `igijon` |
| N KJ82 | `[wajaradas]` | `wajaradas` |
| N KJ83 | `keþan` | `keþan` |
| N KJ84 | `haiwidaz` | `haiwidaz` |
| N KJ88 | `laiþigaz` | `laiþigaz` |
| N KJ89 | `mairlñu` | `mairlŋu` |
| N KJ90 | `widugastiz` | `widugastiz` |
| N KJ92 | `harazaz` | `harazaz` |
| N KJ93 | `[þaliz]` | `þaliz` |
| N KJ94 | `tAitz` | `taitz` |
| N Viking2011;28 | `kelbaþewas` | `kelbaþewas` |
| N Viking2011;28 | `aaasrpkf` | `aaasrpkf` |
| N Viking2011;28 | `aarpaa` | `aarpaa` |
| N Viking2011;28 | `naudigastiz` | `naudigastiz` |
| Nä 10 | `tuwa` | `tuwa` |
| Nä 10 | `tuwa` | `tuwa` |
| Nä 10 | `fuþarkgw` | `fuþarkgw` |
| Nä 10 | `hnijïpzs` | `hnijïpzs` |
| Nä 10 | `tbemlñod` | `tbemlŋod` |
| Ög 171 | `skiþaleubaz` | `skiþaleubaz` |
| Ög 178 | `tuwa` | `tuwa` |
| Ög 178 | `tuwa` | `tuwa` |
| Ög 178 | `fuþarkgw` | `fuþarkgw` |
| Ög 178 | `hnijïpzs` | `hnijïpzs` |
| Ög 178 | `tbemlñod]` | `tbemlŋod` |
| Ög KJ59 | `rAisidokA` | `raisidoka` |
| Ög KJ59 | `kk` | `kk` |
| Ög KJ59 | `kiiii` | `kiiii` |
| Öl NOR2003;26 | `HAin` | `hain` |
| SE IK365,1 | `ee^lil` | `eelil` |
| SE IK365,7 | `ee^lil` | `eelil` |
| Sm IK339 | `alweuiuiluuþ(þ)(a)uuuaewdaluuu` | `alweuiuiluuþþauuuaewdaluuu` |
| Sm NOR1997;24 | `d` | `d` |
| Sö 24 | `saligastiz` | `saligastiz` |
| Sö 32 | `leugaz` | `leugaz` |
| U 1125 | `sïainaz` | `sïainaz` |
| U 877 | `anahaha` | `anahaha` |
| U 877 | `is|` | `is` |
| U Fv1993;234 | `þnfu/wnfu` | `þnfu` |
| Vg 134 | `h` | `h` |
| Vg 207 | `fuþarkgw` | `fuþarkgw` |
| Vg 207 | `tbeml(ñ)(o)d` | `tbemlŋod` |
| Vg 228 | `l¶¶a(þ)odu` | `laþodu` |
| Vg 5 | `gaez` | `gaez` |
| Vg 5 | `na^z` | `naz` |
| Vg 5 | `glata` | `glata` |
| Vg 63 | `unaþou` | `unaþou` |
| Vg 63 | `suhurah` | `suhurah` |
| Vg 63 | `hakuþo` | `hakuþo` |
| Vg 65 | `haukoþuz` | `haukoþuz` |
| Vg IK639 | `e` | `e` |
| Vg IK639 | `(e)^krilaz` | `ekrilaz` |
| Vg IK639 | `alaþo` | `alaþo` |
| Vr 1 | `hite` | `hite` |
| Vr NOR1994;27 | `(f)arkano` | `farkano` |
