# Viking Age inscriptions preview pack

This document records the local, unsigned preview build of the Viking Age Scandinavian inscriptions pack (`2026.12.25-2`). The pack is not committed to git, not signed with the release key, and not published.

## Build command

Build the pack with a release build of `wurda` against the Old Norse preview lexicon pack:

```sh
wurda build inscriptions \
  --corpus /path/to/wurda-inscriptions \
  --source-config /path/to/wurda-inscriptions/config/viking-age.json \
  --inscriptions-dir inscriptions-viking \
  --lexicon /path/to/wurda-lexicon-non-2026.12.25-2.wpk \
  --out /path/to/output \
  --data-version 2026.12.25-2
```

Compression (`--compress`) is enabled automatically for the `viking-age` corpus and emits format `2.1` (zstd-compressed postcard payload).

## Measured build output

- File: `wurda-inscriptions-viking-age-2026.12.25-2.wpk`
- Format: `2.1` (`min_sdk`: `0.8.0`)
- Size: `828,813 B` (`809 KiB`, well below the `5,000,000 B` cap)
- SHA-256: `2551c4af276e881b65c1ae2f39cdb4509aac4159296be95e9f892741e28846a4`
- Lexicon pack verified against: `2026.12.25-2` (`wurda-lexicon-non-2026.12.25-2.wpk`, SHA-256 `bf6f91f8150021193a51c620539e1e497a36a5742c837b0fbc94eb507b10f763`)
- Inscriptions: `3,400`
- Tokens: `34,187`
- Accepted direct links: `11,406` across `237` distinct dictionary entries (`1,660` inscriptions with accepted links)
- Proposed links stripped at build time: `7,256`
- Unconvertible tokens: `0`

## Compatibility note

The `manifest.json` declares `min_sdk: "0.8.0"` because released `wurda` `0.7.0` does not decode `v2.1` zstd payloads. Unsigned local preview builds skip signature verification; bump `wurda` to `0.8.0` before issuing any signed `v2.1` release.

## Licence and attribution

The pack is separate from the dictionary pack and is licensed under `ODbL-1.0 AND DbCL-1.0`. Wherever this data is shown, display the required attribution and link:

> Based on the Scandinavian Runic-text Database, Uppsala University (ODbL), https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas

Do not call the derived dataset or interface "Rundata".
