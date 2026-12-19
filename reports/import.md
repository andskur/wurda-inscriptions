# Rundata Proto-Norse Import Report

Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),
<https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas>.

## Source

- Database: Samnordisk runtextdatabas (Scandinavian Runic-text Database), Uppsala University
- Version: Rundata 3.1 (updated 2018-01-19)
- Archive: `srd2014.zip`
- SHA-256: `7ca23e9ef9355581bacb7dcffe00bf19bbfd67c1f4d4225291b1f0c1f5c3ed2b`
- Downloaded: 2026-12-19
- Licence: `ODbL-1.0 AND DbCL-1.0`

## Selection rule

Records are selected from `RUNDATA.xls` where the `Period/Datering` column
matches either:

- `re.search(r'(?:^|\b)U(?:\b|/|$)', period)` (Proto-Norse `U`, `U/V`, `§A=U`, `U?`), or
- `'urnord' in period.lower()` (explicit Swedish label *urnordisk*).

Mixed-period records (such as `Sö 32 $U/V`) are imported with all sections
preserved verbatim; only sections with `period: "proto_norse"` are tokenised.

## Counts

- Total rows in `RUNDATA.xls`: 11671
- Selected Proto-Norse records: 282
- Mapped inscription files written: 278
- Unmapped records: 4
- Total tokens in Proto-Norse sections: 887
  - `futhark_row`: 1
  - `lacuna`: 149
  - `latin_script`: 11
  - `uncertain_reading`: 12
  - `unmatched_pending`: 714

## Unmapped records

| Rundata signum | Period/Datering | Reason |
| --- | --- | --- |
| `U 584 $U` | U | `ornamental_only` |
| `U 664 U` | U 500-t? | `ornamental_only` |
| `U 1055 †U` | U förvikingatida | `ornamental_only` |
| `DR 11 †U` | U 400-450 | `ornamental_only` |

## Mixed-period records

| Rundata signum | Period/Datering | Sections |
| --- | --- | --- |
| `Sö 32 $U/V` | §A=U 375/400-560/570 (Imer 2007), §B=V | `§A`=proto_norse, `§B`=viking |

## Upstream anomalies preserved verbatim

- `DR IK384 U`: unbalanced brackets in transliteration `{NIC}l---l[I]lþl[IP}ll(l)-`
