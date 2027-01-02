# Inscriptions Pack Release Checklist

Do not sign, tag, or publish an inscriptions pack until every item below is
complete and approved by the maintainer.

## Before release

1. Verify `wurdanet/wurda-inscriptions` repository visibility decision:
   make `wurda-inscriptions` public with the next release when approved.
2. Confirm Uppsala runforum (`runforum@nordiska.uu.se`) has been notified of
   Wurda's use of the Scandinavian Runic-text Database (`srd2014.zip`,
   Rundata 3.1), per its usage terms.
3. Confirm whether Schleswig-area finds filed under `DR` (4 records with
   country `DE`, plus 7 with unknown country) remain in scope.
4. Review proposals in `docs/review-2026-12-19.md`. Any approved links require
   the maintainer's own entry in `reviewers.yaml` with explicit consent before
   setting `basis: "reviewed"`, `status: "accepted"`, `by`, and `date`.
5. Run validation and tests on `main`:
   - `python3 scripts/validate.py`
   - `python3 -m unittest discover -s scripts -p 'test_*.py'`
   - Confirm CI (`ci / Validate Data Repository`) is green.

## Build and verify pack reproducibly

Build twice into separate directories using the pinned `wurda` binary and the
matching released lexicon pack:

```sh
wurda build inscriptions \
  --corpus /path/to/wurda-inscriptions \
  --lexicon /path/to/wurda-lexicon-gem-pro-2026.10.01-1.wpk \
  --out dist-a \
  --data-version YYYY.MM.DD-1

wurda build inscriptions \
  --corpus /path/to/wurda-inscriptions \
  --lexicon /path/to/wurda-lexicon-gem-pro-2026.10.01-1.wpk \
  --out dist-b \
  --data-version YYYY.MM.DD-1

cmp dist-a/wurda-inscriptions-YYYY.MM.DD-1.wpk \
    dist-b/wurda-inscriptions-YYYY.MM.DD-1.wpk
```

Check `dist-a/report.md`:

- Zero build errors.
- `stripped_proposed` matches the number of `status: "proposed"` links in the
  corpus (zero proposed links enter the pack).
- Review `exempt_tokens_by_reason` counts (`lacuna`, `uncertain_reading`,
  `latin_script`, `non_lexical`).

## Signing and attribution (maintainer only)

1. Verify the unsigned pack:
   `wurda verify --unsigned dist-a/wurda-inscriptions-YYYY.MM.DD-1.wpk`
2. Sign locally with the release key (never in CI):
   `wurda sign --key /path/to/release.key dist-a/wurda-inscriptions-YYYY.MM.DD-1.wpk`
3. Verify the signed pack:
   `wurda verify dist-a/wurda-inscriptions-YYYY.MM.DD-1.wpk`
4. Keep ODbL 1.0 + DbCL 1.0 licence files, `ATTRIBUTION.md`, `report.md`, and
   `SHA256SUMS` attached to the release with the required attribution line:
   `Based on the Scandinavian Runic-text Database, Uppsala University (ODbL), https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas`
