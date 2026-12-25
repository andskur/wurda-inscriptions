# Viking Age Import Report

Source archive: `srd2014.zip` (SHA-256 `7ca23e9ef9355581bacb7dcffe00bf19bbfd67c1f4d4225291b1f0c1f5c3ed2b`, Rundata 3.1, updated 2018-01-19).
Records are selected where `Period/Datering` names `V` (including mixed `U/V` and `V/M` records).
The 278 Proto-Norse records under `inscriptions/` are untouched.

## Counts

- Total rows in `RUNDATA.xls`: 11671
- Rows matching period `V`: 3667
- Written to `inscriptions-viking/`: 3404
- Omitted records: 263
- Mixed-period records (`U/V`, `V/M`, or per-section period tags): 56
- Total tokens: 34210
- Tokens with aligned `FVN` reading: 20090
- Tokens marked as proper names (`"` in `FVN`): 5578

## Explicit rune variants (from Rundata `Runtyper` column only)

- `long-branch`: 35
- `short-twig`: 102
- `staveless`: 16
- `unnamed`: 3266

## Validation runtime

- `scripts/validate.py` validates both `inscriptions/` (278 Proto-Norse records) and `inscriptions-viking/` (3,404 Viking Age records) in **7.6 s** wall time (4.58 s CPU).

## Mixed-period records

| Signum | Period/Datering | Sections |
| --- | --- | --- |
| `Öl ATA326-1087-2007` | V/M | `§A`=viking, `§B`=viking |
| `Öl Fv1973;203 $` | V/M | `A`=viking |
| `Öl Fv1976;96A $` | V/M | `§A`=viking, `§B`=viking |
| `Öl Fv1976;96B $` | V/M | `§A`=viking, `§B`=viking |
| `Öl NOR2003;26 U/V` | U/V 560/570-775/800 (Imer 2007) | `A`=viking |
| `Ög ATA5591/61` | V/M | `A`=viking |
| `Ög NOR2001;32` | V/M 1000-t - 1100-t (arkeologisk datering) | `§A`=viking, `§B`=viking |
| `Sö 32 $U/V` | §A=U 375/400-560/570 (Imer 2007), §B=V | `§A`=proto_norse, `§B`=viking |
| `Sm 47` | V/M eller sentida? | `A`=viking |
| `U ANF1937;178A $` | V/M | `§A`=viking, `§B`=viking |
| `U AST1;171` | V/M | `A`=viking |
| `U ATA351-1796-2014` | V/M | `§A`=viking, `§B`=viking |
| `U Fv1979;246` | V/M | `A`=viking |
| `U Fv1986;220C` | V/M 1000-1100-t | `A`=viking |
| `U Fv1992;161A` | V/M | `A`=viking |
| `U Fv1992;161B` | V/M | `§A`=viking, `§B`=viking |
| `U Fv1992;161C $` | V/M | `§A`=viking, `§B`=viking, `§C`=viking |
| `U Fv1992;166 $` | V/M | `§A`=viking, `§BP`=viking, `§BQ`=viking |
| `U Fv1992;167A $` | V/M | `A`=viking |
| `U Fv1992;167C $` | V/M | `§AP`=viking, `§AQ`=viking, `§B`=viking |
| `U Fv1992;168B $` | V/M | `A`=viking |
| `U Fv1992;168C` | V/M | `§A`=viking, `§B`=viking |
| `U KVHAAÅ2008;214 $` | V/M 1000-1200-tal | `A`=viking |
| `U NOR1996;17C` | V/M | `A`=viking |
| `U NOR1996;19 $` | V/M | `A`=viking |
| `U NOR1997;29A` | V/M | `§A`=viking, `§B`=viking |
| `U NOR1997;30F` | V/M | `A`=viking |
| `U NOR1998;25 $` | V/M ca 1100 | `§A`=viking, `§B`=viking, `§A`=viking |
| `U NOR2000;30A $` | V/M 1066-1186 | `A`=viking |
| `U NOR2000;32B $` | V/M 1065-1185 | `§A`=viking, `§B`=viking |
| `U NOR2000;33` | V/M 1055-1175 | `§A`=viking, `§B`=viking |
| `U NOR2001;22A` | V/M | `A`=viking |
| `U NOR2002;29` | V/M | `A`=viking |
| `U SHM34526:735` | V/M | `A`=viking |
| `U Sl2` | V/M | `A`=viking |
| `U Sl117` | V/M | `A`=viking |
| `Gs Fv1993;223` | V/M | `A`=viking |
| `D Fv1984;250` | V/M 1000-1100 | `§A`=viking, `§B`=viking |
| `Bo NIYR5;229A` | V/M | `§P`=viking, `§Q`=viking |
| `G 262` | V/M | `A`=viking |
| `G 361 U/V` | U/V 675-775/800 (Imer 2007) | `§A`=viking, `§B`=viking |
| `DR 405` | V/M 1050-1150 eller något senare | `A`=viking |
| `DR 414` | V/M 1000-1300 | `A`=viking |
| `DR EM85;461B` | V/M 1000-1200 | `A`=viking |
| `DR AUD1999;288 $` | V/M 1000-1200? (Imer 2007) | `§A`=viking, `§B`=viking |
| `DR DKBh66` | V/M 1000-1200 | `§A`=viking, `§B`=viking |
| `DR DKSj97` | V/M | `A`=viking |
| `DR DKSj103 U/V` | U/V 600-800 | `A`=viking |
| `DR Fv1993;227A` | V/M 1000-1100-t | `A`=viking |
| `DR NOR1998;20 M?` | M? (eventuellt V) | `A`=viking |
| `DR NOR2004;8 $` | V/M | `§A`=viking, `§B`=viking |
| `N A22` | V/M | `A`=viking |
| `Or 20` | V/M | `A`=viking |
| `IM MM140 $` | V eller möjligen M | `A`=viking |
| `IM MM141 $` | V utom D som är M troligen 1100-t | `§A`=viking, `§B`=viking, `§C`=viking, `§D`=viking, `§E`=viking, `§F`=viking, `§G`=viking |
| `By Fv1970;248` | V/M | `A`=viking |

## Omitted records

| Signum | Period/Datering | Reason |
| --- | --- | --- |
| `Öl ATA4976/70 $` | V | `ornamental_only` |
| `Öl Fv1911;274C` | V | `ornamental_only` |
| `Öl Fv1917(2);27 $` | V | `ornamental_only` |
| `Öl Köping11` | V | `ornamental_only` |
| `Öl Köping15` | V | `ornamental_only` |
| `Öl Köping19` | V | `ornamental_only` |
| `Öl Köping24` | V | `ornamental_only` |
| `Öl Köping25` | V | `ornamental_only` |
| `Öl Köping31` | V | `ornamental_only` |
| `Öl Köping42` | V | `ornamental_only` |
| `Öl Köping43` | V | `ornamental_only` |
| `Öl Köping72` | V | `ornamental_only` |
| `Öl Köping73` | V | `ornamental_only` |
| `Ög 1 $` | V | `ornamental_only` |
| `Ög 7` | V | `ornamental_only` |
| `Ög 12` | V | `ornamental_only` |
| `Ög 36 †` | V | `ornamental_only` |
| `Ög 36B †` | V | `ornamental_only` |
| `Ög 48` | V | `ornamental_only` |
| `Ög 55` | V | `ornamental_only` |
| `Ög 58 †$` | V | `ornamental_only` |
| `Ög 72 †` | V | `ornamental_only` |
| `Ög 80 †` | V | `ornamental_only` |
| `Ög 87` | V | `ornamental_only` |
| `Ög 116` | V | `ornamental_only` |
| `Ög 125 †` | V | `ornamental_only` |
| `Ög 126 †` | V | `ornamental_only` |
| `Ög 138 †` | V | `ornamental_only` |
| `Ög 182` | V | `ornamental_only` |
| `Ög 185 †$` | V | `ornamental_only` |
| `Ög 242` | V | `ornamental_only` |
| `Ög 243` | V | `ornamental_only` |
| `Ög 244` | V | `ornamental_only` |
| `Ög ATA2047/56` | V | `ornamental_only` |
| `Ög ATA4374/56A` | V | `ornamental_only` |
| `Ög ATA4374/56B` | V | `ornamental_only` |
| `Ög ATA5366/56 †` | V | `ornamental_only` |
| `Ög ATA6266/59B` | V | `ornamental_only` |
| `Ög ATA6550/59F` | V | `ornamental_only` |
| `Ög ATA2458/61 †` | V | `ornamental_only` |
| `Ög ATA5586/61` | V | `ornamental_only` |
| `Ög ATA6576/62B` | V | `ornamental_only` |
| `Ög ATA6577/62A` | V | `ornamental_only` |
| `Ög ATA6577/62B` | V | `ornamental_only` |
| `Ög ATA6577/62C` | V | `ornamental_only` |
| `Ög ATA6577/62D` | V | `ornamental_only` |
| `Ög ATA322-3593-2005B` | V | `ornamental_only` |
| `Ög ATA322-3593-2005C` | V | `ornamental_only` |
| `Ög ATA322-165-2006A` | V | `ornamental_only` |
| `Ög ATA322-1298-2011` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:1` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:5` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:8` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:13` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:14` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:15` | V | `ornamental_only` |
| `Ög ATA322-4035-2011:17` | V | `ornamental_only` |
| `Ög ATA351-469-2013:1` | V | `ornamental_only` |
| `Ög ATA351-469-2013:3` | V | `ornamental_only` |
| `Ög ATA351-2875-2013D` | V | `ornamental_only` |
| `Ög Carlsson2007;9` | V | `ornamental_only` |
| `Ög Carlsson2012;19` | V | `ornamental_only` |
| `Ög Fv1959;243` | V | `ornamental_only` |
| `Ög Fv1959;247` | V | `ornamental_only` |
| `Ög Fv1969;306` | V | `ornamental_only` |
| `Ög Hedvall2013;13` | V | `ornamental_only` |
| `Ög HedvallMenander26` | V 1000-t - b 1100-t | `ornamental_only` |
| `Ög HedvallMenander27` | V 1000-t - b 1100-t | `ornamental_only` |
| `Ög HedvallMenander114` | V | `ornamental_only` |
| `Ög HedvallMenander123` | V | `ornamental_only` |
| `Ög HedvallMenander125` | V | `ornamental_only` |
| `Ög HedvallMenander128` | V | `ornamental_only` |
| `Ög HedvallMenander129` | V | `ornamental_only` |
| `Ög HedvallMenander132` | V | `ornamental_only` |
| `Ög HedvallMenander133` | V | `ornamental_only` |
| `Ög HedvallMenander134` | V | `ornamental_only` |
| `Ög HedvallMenander165` | V | `ornamental_only` |
| `Ög HedvallMenander167` | V | `ornamental_only` |
| `Ög HedvallMenander443` | V | `ornamental_only` |
| `Ög HedvallMenander473` | V | `ornamental_only` |
| `Ög HedvallMenander494` | V | `ornamental_only` |
| `Ög HedvallMenander496` | V | `ornamental_only` |
| `Ög HedvallMenander497` | V | `ornamental_only` |
| `Ög Hov1;14` | V | `ornamental_only` |
| `Ög Hov5;18` | V | `ornamental_only` |
| `Ög Hov7;19` | V | `ornamental_only` |
| `Ög Hov10;20` | V | `ornamental_only` |
| `Ög Hov13;22` | V | `ornamental_only` |
| `Ög Hov16;23` | V | `ornamental_only` |
| `Ög Hov18;24` | V | `ornamental_only` |
| `Ög Hov20;24` | V | `ornamental_only` |
| `Ög Hov21;24` | V | `ornamental_only` |
| `Ög Hov22-23;25` | V | `ornamental_only` |
| `Ög Hov24;25` | V | `ornamental_only` |
| `Ög Hov25;25` | V | `ornamental_only` |
| `Ög Hov27;25` | V | `ornamental_only` |
| `Ög Hov30;26` | V | `ornamental_only` |
| `Ög Hov33;27` | V | `ornamental_only` |
| `Ög Hov35;28` | V | `ornamental_only` |
| `Ög Hov36;28` | V | `ornamental_only` |
| `Ög Hov38;29` | V | `ornamental_only` |
| `Ög Hov41;30` | V | `ornamental_only` |
| `Ög Hov45-69;31` | V | `ornamental_only` |
| `Ög Hov70-87;31` | V | `ornamental_only` |
| `Ög Hov98-99;36` | V | `ornamental_only` |
| `Ög N254` | V | `ornamental_only` |
| `Ög N255` | V | `ornamental_only` |
| `Ög N258` | V | `ornamental_only` |
| `Ög N259A` | V | `ornamental_only` |
| `Ög N259B` | V | `ornamental_only` |
| `Ög N262C` | V | `ornamental_only` |
| `Ög N271` | V | `ornamental_only` |
| `Ög N278` | V | `ornamental_only` |
| `Ög N279` | V | `ornamental_only` |
| `Ög N280` | V | `ornamental_only` |
| `Ög N281A` | V | `ornamental_only` |
| `Ög N281B` | V | `ornamental_only` |
| `Ög N282` | V | `ornamental_only` |
| `Ög N291` | V | `ornamental_only` |
| `Ög N292` | V | `ornamental_only` |
| `Ög N293A $` | V | `ornamental_only` |
| `Ög N293B $` | V | `ornamental_only` |
| `Ög NOR2001;29` | V 1000-t - b 1100-t | `ornamental_only` |
| `Ög NOR2001;30B` | V 1000-t - b 1100-t | `ornamental_only` |
| `Ög NOR2002;39B $` | V 1000-t - b 1100-t | `ornamental_only` |
| `Ög NOR2003;24B $` | V 1000-t - b 1100-t | `ornamental_only` |
| `Ög SHM16810` | V | `ornamental_only` |
| `Ög SHM20106:2695` | V | `ornamental_only` |
| `Ög SHM25095:273` | V | `ornamental_only` |
| `Sö 77` | V | `ornamental_only` |
| `Sö 87 †` | V | `ornamental_only` |
| `Sö 95` | V | `ornamental_only` |
| `Sö 99` | V | `ornamental_only` |
| `Sö 100` | V | `ornamental_only` |
| `Sö 114 †` | V | `ornamental_only` |
| `Sö 117` | V | `ornamental_only` |
| `Sö 146 †` | V | `ornamental_only` |
| `Sö 193` | V | `ornamental_only` |
| `Sö 201` | V | `ornamental_only` |
| `Sö 313` | V | `ornamental_only` |
| `Sö 322` | V | `ornamental_only` |
| `Sö 371` | V | `ornamental_only` |
| `Sö ATA5165/58` | V | `ornamental_only` |
| `Sö ATA6294/59` | V | `ornamental_only` |
| `Sö EMÅ1960;5` | V | `ornamental_only` |
| `Sö Fv1948;301` | V | `ornamental_only` |
| `Sö Fv1958;247A` | V | `ornamental_only` |
| `Sö Fv1958;247B` | V | `ornamental_only` |
| `Sö Fv1958;247C` | V | `ornamental_only` |
| `Sö Fv1958;247D` | V/M | `ornamental_only` |
| `Sö Fv1984;254` | V | `ornamental_only` |
| `Sö Sb1963;149` | V | `ornamental_only` |
| `Sm 108 †` | V | `ornamental_only` |
| `Sm Fv1959;104` | V | `ornamental_only` |
| `Sm Fv1959;105A` | V | `ornamental_only` |
| `Sm Fv1959;105B` | V | `ornamental_only` |
| `Sm Fv1959;105C` | V | `ornamental_only` |
| `Sm SmK2002;208` | V | `ornamental_only` |
| `Vg 27B $` | V ca 1100 | `ornamental_only` |
| `Vg ATA3940/64` | V | `ornamental_only` |
| `Vg Fv1968;283` | V | `ornamental_only` |
| `Vg GVMV;89` | V ca 1100 | `ornamental_only` |
| `U 26` | V | `ornamental_only` |
| `U 27` | V | `ornamental_only` |
| `U 157 $` | V | `ornamental_only` |
| `U 187 †` | V | `ornamental_only` |
| `U 197 †` | V | `ornamental_only` |
| `U 218 †` | V | `ornamental_only` |
| `U 230` | V | `ornamental_only` |
| `U 248` | V | `ornamental_only` |
| `U 281B $` | V | `ornamental_only` |
| `U 299` | V | `ornamental_only` |
| `U 396` | V | `ornamental_only` |
| `U 499 †` | V | `ornamental_only` |
| `U 548` | V | `ornamental_only` |
| `U 564` | V | `ornamental_only` |
| `U 601 †` | V | `ornamental_only` |
| `U 612` | V | `ornamental_only` |
| `U 693` | V | `ornamental_only` |
| `U 694 †` | V | `ornamental_only` |
| `U 702` | V | `ornamental_only` |
| `U 704` | V | `ornamental_only` |
| `U 709` | V | `ornamental_only` |
| `U 711` | V | `ornamental_only` |
| `U 717` | V | `ornamental_only` |
| `U 725 †` | V | `ornamental_only` |
| `U 728` | V | `ornamental_only` |
| `U 743 †` | V | `ornamental_only` |
| `U 748` | V | `ornamental_only` |
| `U 772` | V | `ornamental_only` |
| `U 783 $` | V | `ornamental_only` |
| `U 787` | V | `ornamental_only` |
| `U 801` | V | `ornamental_only` |
| `U 820 $` | V | `ornamental_only` |
| `U 822` | V | `ornamental_only` |
| `U 833 †` | V | `ornamental_only` |
| `U 850 †` | V | `ornamental_only` |
| `U 858` | V | `ornamental_only` |
| `U 869` | V | `ornamental_only` |
| `U 882` | V | `ornamental_only` |
| `U 917B` | V | `ornamental_only` |
| `U 936 †` | V | `ornamental_only` |
| `U 966` | V | `ornamental_only` |
| `U 979` | V | `ornamental_only` |
| `U 1001 $` | V ev. 800-t | `ornamental_only` |
| `U 1004` | V | `ornamental_only` |
| `U 1112 †` | V | `ornamental_only` |
| `U 1124` | V | `ornamental_only` |
| `U 1147 †` | V | `ornamental_only` |
| `U 1150` | V | `ornamental_only` |
| `U 1171` | V | `ornamental_only` |
| `U ATA7269/60F` | V | `ornamental_only` |
| `U ATA7269/60G` | V | `ornamental_only` |
| `U ATA7269/60H` | V | `ornamental_only` |
| `U ATA365/61A` | V | `ornamental_only` |
| `U ATA365/61B` | V | `ornamental_only` |
| `U ATA365/61C` | V | `ornamental_only` |
| `U ATA2753/74` | V | `ornamental_only` |
| `U ATA4753/75` | V | `ornamental_only` |
| `U ATA5856/75` | V | `ornamental_only` |
| `U ATA322-326-2000` | V | `ornamental_only` |
| `U ATA323-3559-2003` | V | `ornamental_only` |
| `U ATA322-4014-2011:1` | V | `ornamental_only` |
| `U ATA322-4014-2011:3` | V | `ornamental_only` |
| `U ATA322-4034-2011` | V | `ornamental_only` |
| `U ATA321-1786-2012` | V | `ornamental_only` |
| `U ATA351-1904-2013` | V | `ornamental_only` |
| `U Fv1955;219` | V | `ornamental_only` |
| `U Fv1955;222` | V | `ornamental_only` |
| `U Fv1959;256` | V | `ornamental_only` |
| `U Fv1969;304B` | V | `ornamental_only` |
| `U Fv1971;211A` | V | `ornamental_only` |
| `U Fv1971;213B` | V | `ornamental_only` |
| `U Fv1972;274B` | V | `ornamental_only` |
| `U Fv1972;274C` | V | `ornamental_only` |
| `U Fv1973;197A` | V | `ornamental_only` |
| `U Fv1973;198B` | V | `ornamental_only` |
| `U Fv1973;199` | V | `ornamental_only` |
| `U Fv1975;168` | V | `ornamental_only` |
| `U Fv1977;162A` | V | `ornamental_only` |
| `U Fv1979;241` | V | `ornamental_only` |
| `U Fv1992;167B` | V? | `ornamental_only` |
| `U Fv1992;168A` | V? | `ornamental_only` |
| `U NOR2000;36` | V | `ornamental_only` |
| `U NOR2002;33F $` | V | `ornamental_only` |
| `Vs 2` | V | `ornamental_only` |
| `Vs 10` | V | `ornamental_only` |
| `Nä 5` | V | `ornamental_only` |
| `Nä 6` | V | `ornamental_only` |
| `Nä 7 †` | V | `ornamental_only` |
| `Nä 21` | V s 1000-t | `ornamental_only` |
| `Nä 27` | V | `ornamental_only` |
| `Nä FBB1978;69` | V | `ornamental_only` |
| `Nä NOR1995;18` | V | `ornamental_only` |
| `Gs 5` | V | `ornamental_only` |
| `Hs 4` | V | `ornamental_only` |
| `SE SHMFid45487` | V? | `ornamental_only` |
| `DR 284` | V efter-Jelling | `ornamental_only` |
| `DR 285 †` | V efter-Jelling | `ornamental_only` |
| `DR 286 †` | V efter-Jelling | `ornamental_only` |
| `DR 290` | V 1000-t | `ornamental_only` |
| `DR EM85;274` | V | `ornamental_only` |
| `DR EM85;539A` | V | `ornamental_only` |

## Swedish terms left untranslated (not sourced in `data/vocabulary-sv-en.tsv`)

Total distinct untranslated terms: 425. Each record preserves the verbatim Swedish string in `*_sv` and stores `null` in `*_en`.

| Category | Swedish term | Count |
| --- | --- | --- |
| `material` | röd gävlesandsten | 16 |
| `object_type` | fragment av gravhäll, lockhäll | 8 |
| `material` | röd ringerike-sandsten | 7 |
| `material` | ljus grovkornig granit | 6 |
| `material` | granitgnejs | 5 |
| `material` | rödgrå grovkornig granit | 5 |
| `material` | amfibolit | 4 |
| `material` | blågrå grovkornig granit | 4 |
| `material` | grå ortocerkalksten | 4 |
| `material` | ljusgrå granit | 4 |
| `material` | mörkröd sandsten | 4 |
| `material` | röd fältspatsrik granit | 4 |
| `material` | rödbrun sandsten | 4 |
| `object_type` | 2 sammanhörande fragment av runsten | 4 |
| `material` | blågrå stenart | 3 |
| `material` | granit/gnejs | 3 |
| `material` | gråbrun kalksten | 3 |
| `material` | gråröd sandsten | 3 |
| `material` | gulröd sandsten | 3 |
| `material` | jotnisk sandsten | 3 |
| `material` | ljus gnejsgranit | 3 |
| `material` | ljus kalksten | 3 |
| `material` | marmor | 3 |
| `material` | mörk gnejs | 3 |
| `material` | röd kalksten | 3 |
| `material` | rödaktig sandsten | 3 |
| `material` | rödbrun kalksten | 3 |
| `material` | rödgrå gnejsgranit | 3 |
| `material` | violettbrun kalksten | 3 |
| `object_type` | bleck (amulett) | 3 |
| `object_type` | fragment av gravhäll, gavelhäll | 3 |
| `object_type` | gravhäll, lockhäll | 3 |
| `object_type` | jordfast block | 3 |
| `object_type` | rembeslag | 3 |
| `object_type` | skopa | 3 |
| `object_type` | skål | 3 |
| `material` | blågrå | 2 |
| `material` | blågrå finkornig granit | 2 |
| `material` | blågrå gnejs | 2 |
| `material` | blågrå kalksten | 2 |
| `material` | blågrå skiffrig stenart | 2 |
| `material` | brungrå gnejs | 2 |
| `material` | brungrå kalksten | 2 |
| `material` | finkornig rödaktig gnejs | 2 |
| `material` | glimmerkvartsit | 2 |
| `material` | glimmerrik gnejs | 2 |
| `material` | granit med gulaktigt ytskikt | 2 |
| `material` | granit med rödaktiga inslag | 2 |
| `material` | granit(?) | 2 |
| `material` | grå gnejs | 2 |
| `material` | grå gnejsig granit | 2 |
| `material` | grå medelkornig granit | 2 |
| `material` | gråaktig kalksten | 2 |
| `material` | gråblå granit | 2 |
| `material` | gråspräcklig granit | 2 |
| `material` | gråsvart granit | 2 |
| `material` | gråvit sandsten | 2 |
| `material` | kalksten (lersten) | 2 |
| `material` | kvartsrik granit | 2 |
| `material` | ljus finkornig granit | 2 |
| `material` | ljus kvartsrik granit | 2 |
| `material` | ljusgrå rödaktig granit | 2 |
| `material` | ljusgrå sandsten | 2 |
| `material` | ljusröd grovkornig granit | 2 |
| `material` | läder | 2 |
| `material` | mörkgrå kalksten | 2 |
| `material` | pressad smålandsporfyr | 2 |
| `material` | revben | 2 |
| `material` | röd gnejs | 2 |
| `material` | rödaktig grovkornig granit | 2 |
| `material` | rödgrå finkornig granit | 2 |
| `material` | rödgrå gävlesandsten | 2 |
| `material` | slirgnejs | 2 |
| `material` | svartaktig granit | 2 |
| `material` | ögongranit | 2 |
| `object_type` | 2 sammanhörande fragment av gravhäll | 2 |
| `object_type` | bildsten med rester av runinskrift | 2 |
| `object_type` | botten till dosformigt spänne | 2 |
| `object_type` | fragment av gravhäll? | 2 |
| `object_type` | fragment av runsten i bildstensform | 2 |
| `object_type` | gammalt iriskt stenkors | 2 |
| `object_type` | gavelsten i gravkista | 2 |
| `object_type` | kors | 2 |
| `object_type` | runkavel | 2 |
| `object_type` | skaft | 2 |
| `object_type` | spännbuckla i form av djurhuvud | 2 |
| `object_type` | stenfragment | 2 |
| `object_type` | trästycke | 2 |
| `object_type` | vävlod | 2 |
| `material` | amfibolit i möte med rosafärgad gnejs | 1 |
| `material` | amfibolit med vita mineralinslag | 1 |
| `material` | ben av får eller get | 1 |
| `material` | ben av får(?) | 1 |
| `material` | biotitglimmerskiffer | 1 |
| `material` | biotitgnejs | 1 |
| `material` | blåaktig gnejsgranit | 1 |
| `material` | blågrå glimmerrik gnejs | 1 |
| `material` | blågrå glimmerskiffer | 1 |
| `material` | blågrå gnejsgranit | 1 |
| `material` | blåsvart basisk stenart | 1 |
| `material` | blåsvart finkornig skiffrig gnejsgranit | 1 |
| `material` | brunaktig grå granit | 1 |
| `material` | delvis rödaktig granit | 1 |
| `material` | finkornig gnejs | 1 |
| `material` | finkornig gnejs med röda inslag | 1 |
| `material` | finkornig gnejsgranit | 1 |
| `material` | finkornig grå gnejs omväxlande med röda skikt | 1 |
| `material` | finkornig rödaktig gnejs med inslag av mörkare mineral | 1 |
| `material` | finkornig rödaktig gnejs med tydliga inslag av pegmatit | 1 |
| `material` | finkristallisk granit | 1 |
| `material` | flagrande stenart | 1 |
| `material` | glimmeraktig gnejs | 1 |
| `material` | glimmergnejs | 1 |
| `material` | glimmergranit | 1 |
| `material` | glimmerhaltig gnejs | 1 |
| `material` | glimmerskiffer(?) | 1 |
| `material` | gnejs av olika skikt | 1 |
| `material` | gnejs eller diabas | 1 |
| `material` | gnejs med inslag av kvarts och glimmer | 1 |
| `material` | gnejs med vittrad yta | 1 |
| `material` | granatamfibolit | 1 |
| `material` | granatådergnejs | 1 |
| `material` | granit med bruna fläckar | 1 |
| `material` | granit med bruna inslag | 1 |
| `material` | granit med flagrande vitt ytskikt | 1 |
| `material` | granit med korn av svart glimmer och vit kvarts | 1 |
| `material` | granit med ljusgula inslag | 1 |
| `material` | granit med ljusröd skiftning | 1 |
| `material` | granit med ljusröda inslag | 1 |
| `material` | granit med mörka och grönaktiga inslag | 1 |
| `material` | granit med mörkare inslag | 1 |
| `material` | granit med röda inslag | 1 |
| `material` | granit med skiftningar i ljusrött | 1 |
| `material` | granit med vit kvartsyta | 1 |
| `material` | granodiorit | 1 |
| `material` | grov (gnejs)granit | 1 |
| `material` | grov grå ortocerkalksten | 1 |
| `material` | grov rödaktig gnejs | 1 |
| `material` | grovkornig amfibolit med inslag av ljus plagioklas | 1 |
| `material` | grovkornig gnejs | 1 |
| `material` | grovkornig grå granit med kristallinska inslag | 1 |
| `material` | grovkornig röd granit | 1 |
| `material` | grå gnejs och granatamfibolit | 1 |
| `material` | grå gnejsgranit | 1 |
| `material` | grå granit med pegmatit | 1 |
| `material` | grå granit med röda inslag | 1 |
| `material` | grå granit med rödaktiga inslag | 1 |
| `material` | grå granit med svart inslag | 1 |
| `material` | grå granit med svarta och röda inslag | 1 |
| `material` | grå granit med vita inslag | 1 |
| `material` | grå grovkornig granit | 1 |
| `material` | grå kornig stenart | 1 |
| `material` | grå och brunaktig granit | 1 |
| `material` | grå och röd kalksten | 1 |
| `material` | grå och rödaktig granit | 1 |
| `material` | grå och vit granit | 1 |
| `material` | grå skiffrig stenart | 1 |
| `material` | grå stenart | 1 |
| `material` | grå-gråbrun sandsten | 1 |
| `material` | gråblå och skiffrig | 1 |
| `material` | gråbrun glimmrande skiffer | 1 |
| `material` | gråbrun sandsten | 1 |
| `material` | gråbrunröd sandsten | 1 |
| `material` | gråröd finkornig granit | 1 |
| `material` | gråröd gnejsgranit med kvartsinslag | 1 |
| `material` | gråröd gävlesandsten | 1 |
| `material` | gråröd kalksten | 1 |
| `material` | gråsvart glimmerrik granit | 1 |
| `material` | gråsvart gnejsgranit | 1 |
| `material` | grönflammig lilatonad kalksten | 1 |
| `material` | gröngrå granit | 1 |
| `material` | grönsten (amulett) | 1 |
| `material` | grönsten (kloritserad diabas) | 1 |
| `material` | grönsten med porfyrisk struktur | 1 |
| `material` | gulgrå gävlesandsten | 1 |
| `material` | gulgrå kalksten | 1 |
| `material` | gulgrå sandsten | 1 |
| `material` | gävlesandsten | 1 |
| `material` | idegran | 1 |
| `material` | kalksten med runinskrift | 1 |
| `material` | kloritserat Vetlandasediment | 1 |
| `material` | ko eller häst | 1 |
| `material` | koben | 1 |
| `material` | konglomerat | 1 |
| `material` | konglomerat (gnejs) | 1 |
| `material` | kornig och strimmig gnejs | 1 |
| `material` | kraftfull amfibolit med inslag av vit fältspat | 1 |
| `material` | kristallin gnejsgranit | 1 |
| `material` | kvartsit (Hardebergasandsten) | 1 |
| `material` | kvartsitisk skiffer | 1 |
| `material` | kvartsrik grå granit | 1 |
| `material` | leptit | 1 |
| `material` | ljus granit med flagrande yta | 1 |
| `material` | ljus granit med kvartsinslag | 1 |
| `material` | ljus granit med vit kvarts | 1 |
| `material` | ljus granit svagt rödaktig | 1 |
| `material` | ljus granitgnejs | 1 |
| `material` | ljus gråröd granit | 1 |
| `material` | ljus gråröd sandsten | 1 |
| `material` | ljus nästan vit granit | 1 |
| `material` | ljus rödbrun sandsten | 1 |
| `material` | ljus svagt rödaktig kvartsit | 1 |
| `material` | ljusblå kalksten | 1 |
| `material` | ljusgrå finkornig granit | 1 |
| `material` | ljusgrå gnejs | 1 |
| `material` | ljusgrå gnejsgranit | 1 |
| `material` | ljusgrå granit med ljusröda skiftningar | 1 |
| `material` | ljusgrå granit med röda inslag | 1 |
| `material` | ljusgrå grovkornig granit | 1 |
| `material` | ljusgrå strimmig granit | 1 |
| `material` | ljusröd finkornig granit | 1 |
| `material` | ljusröd fältspatsrik granit | 1 |
| `material` | ljusröd granit med gråa inslag | 1 |
| `material` | ljusröd grovkornig gnejsgranit | 1 |
| `material` | ljusröd kalksten | 1 |
| `material` | ljusröd medelkornig gnejs | 1 |
| `material` | ljusröd nästan skär gnejs | 1 |
| `material` | ländkota(?) | 1 |
| `material` | lövträ | 1 |
| `material` | lövträ (ek?) | 1 |
| `material` | medel till grovkornig rödaktig granit | 1 |
| `material` | medel till grovkornig svagt rödaktig granit | 1 |
| `material` | medel- till grovkornig gnejs | 1 |
| `material` | medelkornig gnejs | 1 |
| `material` | medelkornig röd granit | 1 |
| `material` | migmatit | 1 |
| `material` | mycket tät gnejsgranit med tydligt granitiskt inslag | 1 |
| `material` | mörk diabas | 1 |
| `material` | mörk glimmerrik gnejs | 1 |
| `material` | mörk gnejsgranit | 1 |
| `material` | mörk granit med brunt ytskikt | 1 |
| `material` | mörk granit med ljusrött ytskikt | 1 |
| `material` | mörk grovkornig granit | 1 |
| `material` | mörkblå granit | 1 |
| `material` | mörkbrun sandsten | 1 |
| `material` | mörkgrå | 1 |
| `material` | mörkgrå finkornig granit | 1 |
| `material` | mörkgrå glimmerskiffer | 1 |
| `material` | mörkgrå gnejs | 1 |
| `material` | mörkgrå grovkornig granit | 1 |
| `material` | mörkgrå till grön kvartsitisk sandsten | 1 |
| `material` | mörkröd gävlesandsten | 1 |
| `material` | mörkt blågrön diabas | 1 |
| `material` | olivindiabas | 1 |
| `material` | ortocerkalksten | 1 |
| `material` | pergament | 1 |
| `material` | pilträ | 1 |
| `material` | ringerike-sandsten | 1 |
| `material` | rosaaktiv finkornig gnejs | 1 |
| `material` | rådjur(?) | 1 |
| `material` | röd finkornig gnejs | 1 |
| `material` | röd gnejsgranit | 1 |
| `material` | röd gnejsig ögongranit | 1 |
| `material` | röd granit med fläckig yta | 1 |
| `material` | röd granit med grått ytskikt | 1 |
| `material` | röd granit med ljusgrått ytskikt | 1 |
| `material` | röd granit med vita inslag | 1 |
| `material` | röd granit med vitfläckigt ytskikt | 1 |
| `material` | röd grovkornig gnejs med inslag av glimmer | 1 |
| `material` | röd grovkornig granit | 1 |
| `material` | röd gävle-mälarsandsten | 1 |
| `material` | röd jotnisk sandsten | 1 |
| `material` | röd medelkornig granit | 1 |
| `material` | rödaktig fältspatsrik granit | 1 |
| `material` | rödaktig kalksten | 1 |
| `material` | rödaktig medel till grovkornig granit | 1 |
| `material` | rödaktig medelkornig gnejs | 1 |
| `material` | rödgrå granit med ljusgröna inslag | 1 |
| `material` | rödgrå granit med röda strimmor | 1 |
| `material` | rödgrå granit med svarta inslag | 1 |
| `material` | rödgrå kalksten | 1 |
| `material` | rödgrå sandsten | 1 |
| `material` | rödgul gävlesandsten | 1 |
| `material` | rödgul sandsten | 1 |
| `material` | rödlätt medel/grovkornig hornbländegranit | 1 |
| `material` | rödlätt medelkornig granit | 1 |
| `material` | rödvit kalksten | 1 |
| `material` | sedimentgnejs | 1 |
| `material` | silver (förgylld) | 1 |
| `material` | skiffer, pressad smålandsporfyr | 1 |
| `material` | skifferhaltig gråsten | 1 |
| `material` | skifferrik gnejs | 1 |
| `material` | skiffrig bergart | 1 |
| `material` | skiffrig gnejsgranit | 1 |
| `material` | skiffrig stenart | 1 |
| `material` | smålandsporfyr | 1 |
| `material` | spräcklig grå granit | 1 |
| `material` | spräcklig rödaktig granit | 1 |
| `material` | strimmig gnejs | 1 |
| `material` | svart glimmerrik granit | 1 |
| `material` | svart skiffer | 1 |
| `material` | svartgrå gnejsgranit | 1 |
| `material` | svartgrå granit | 1 |
| `material` | sykamor (lönn) | 1 |
| `material` | trä och koppar | 1 |
| `material` | täljsten? | 1 |
| `material` | valben | 1 |
| `material` | vit sandsten | 1 |
| `material` | vitröd granit | 1 |
| `material` | ådergnejs | 1 |
| `material` | ådrig gnejs | 1 |
| `material` | ölandskalksten | 1 |
| `object_type` | 2 delar av runsten | 1 |
| `object_type` | 3 sammanhörande fragment av runsten | 1 |
| `object_type` | 4 fragment av bildsten med runor | 1 |
| `object_type` | 4 fragment av en runsten | 1 |
| `object_type` | 4 ristade fragment av gravhällar varav 1 med runor | 1 |
| `object_type` | 7 sammanfogade fragment av runsten | 1 |
| `object_type` | 8 fragment (5 sammanfogade) av runsten | 1 |
| `object_type` | arabiskt mynt använt som amulett | 1 |
| `object_type` | bit av kranium | 1 |
| `object_type` | bleck, hänge | 1 |
| `object_type` | botten till spännbuckla | 1 |
| `object_type` | bronsbit (amulett) | 1 |
| `object_type` | del av ringnål | 1 |
| `object_type` | eventuellt gravhäll | 1 |
| `object_type` | fragment av bärnstensring | 1 |
| `object_type` | fragment av gravhäll (el gravkista) | 1 |
| `object_type` | fragment av gravhäll troligen gavelhäll | 1 |
| `object_type` | fragment av gravhäll(?) | 1 |
| `object_type` | fragment av gravhäll, eskilstunakista | 1 |
| `object_type` | fragment av gravhäll, gavelhäll till eskilstunakista | 1 |
| `object_type` | fragment av gravhäll, lockhäll av eskilstunakista | 1 |
| `object_type` | fragment av gravhäll, lockhäll till eskilstunakista | 1 |
| `object_type` | fragment av lockhäll till gravkista | 1 |
| `object_type` | fragment av nål | 1 |
| `object_type` | fragment av runsten i bildstenform | 1 |
| `object_type` | fragment av runsten i bildstensform "dvärgsten" | 1 |
| `object_type` | fragment av runsten med bildstensform | 1 |
| `object_type` | fragment av skål | 1 |
| `object_type` | fragment av stammen av ett stenkors | 1 |
| `object_type` | fragment av stenåldersyxa | 1 |
| `object_type` | fragment runsten eller gravhäll | 1 |
| `object_type` | gavel- och sidohällar av en gravkista | 1 |
| `object_type` | gavelhäll till kista | 1 |
| `object_type` | gavelsten till kista | 1 |
| `object_type` | granitskärva | 1 |
| `object_type` | gravhäll i två delar | 1 |
| `object_type` | gravhäll(?) | 1 |
| `object_type` | gravhäll, eskilstunakista | 1 |
| `object_type` | gravhäll, lockhäll till eskilstunakista | 1 |
| `object_type` | gravsten | 1 |
| `object_type` | handsknål [4] | 1 |
| `object_type` | handskrift | 1 |
| `object_type` | hjorthorn | 1 |
| `object_type` | hörntand | 1 |
| `object_type` | kam (3) | 1 |
| `object_type` | kam [5] | 1 |
| `object_type` | kamfodral | 1 |
| `object_type` | kamskena | 1 |
| `object_type` | kamskena, fragment | 1 |
| `object_type` | keltisk brosch | 1 |
| `object_type` | kistlockformad gravhäll | 1 |
| `object_type` | kittel | 1 |
| `object_type` | klämma för kamtillverkning | 1 |
| `object_type` | kniv (bryne) | 1 |
| `object_type` | kors avsett att ligga | 1 |
| `object_type` | kvadersten | 1 |
| `object_type` | käpp | 1 |
| `object_type` | lejonfigur | 1 |
| `object_type` | litet fragment av stenkors | 1 |
| `object_type` | lodrät berghäll | 1 |
| `object_type` | läderslida [5] | 1 |
| `object_type` | massiv stenkista | 1 |
| `object_type` | metallbit | 1 |
| `object_type` | myntliknande föremål | 1 |
| `object_type` | många fragment av runsten | 1 |
| `object_type` | nedre delen av en runsten | 1 |
| `object_type` | paddel | 1 |
| `object_type` | pilspets | 1 |
| `object_type` | platta slagen med myntprov | 1 |
| `object_type` | praktmynt | 1 |
| `object_type` | prylskaft | 1 |
| `object_type` | relief | 1 |
| `object_type` | relikskrin | 1 |
| `object_type` | revben, fragment, 7 st | 1 |
| `object_type` | ring | 1 |
| `object_type` | ringspänne | 1 |
| `object_type` | runben [19] | 1 |
| `object_type` | runben [20] | 1 |
| `object_type` | runben [22] | 1 |
| `object_type` | runben [23] | 1 |
| `object_type` | runben [24] | 1 |
| `object_type` | runben [25] | 1 |
| `object_type` | runben [27] | 1 |
| `object_type` | runben [35] | 1 |
| `object_type` | runben [36] | 1 |
| `object_type` | runben [40] | 1 |
| `object_type` | runben, lårben, fragment | 1 |
| `object_type` | runben, revben (amulett) | 1 |
| `object_type` | runbleck | 1 |
| `object_type` | runbricka | 1 |
| `object_type` | runsten i tre delar | 1 |
| `object_type` | runsten, flyttblock | 1 |
| `object_type` | runsten, tillhuggen till byggämne | 1 |
| `object_type` | runt stenlock till metallkärl | 1 |
| `object_type` | skafthålsyxa av sten | 1 |
| `object_type` | skifferbit | 1 |
| `object_type` | skifferbit i form av kniv | 1 |
| `object_type` | släde | 1 |
| `object_type` | sländhjul | 1 |
| `object_type` | sländtrissa? | 1 |
| `object_type` | solurssten | 1 |
| `object_type` | spann | 1 |
| `object_type` | spatserkäpp | 1 |
| `object_type` | spelbricka | 1 |
| `object_type` | sticka | 1 |
| `object_type` | svärdsskida | 1 |
| `object_type` | sänke | 1 |
| `object_type` | sönderbrutet kors | 1 |
| `object_type` | trissa | 1 |
| `object_type` | troligen gravhäll | 1 |
| `object_type` | träföremål | 1 |
| `object_type` | träföremål med ornament | 1 |
| `object_type` | trähandtag med doppsko av kopparlegering | 1 |
| `object_type` | trälapp | 1 |
| `object_type` | träslå | 1 |
| `object_type` | trästicka | 1 |
| `object_type` | trästycke liknande ett knivblad | 1 |
| `object_type` | trätapp | 1 |
| `object_type` | vänster revben | 1 |
| `object_type` | vävbricka | 1 |
| `object_type` | yxa | 1 |
| `object_type` | ändskoning till rem | 1 |
| `object_type` | överliggare av sten till dörr | 1 |
