# Contributing to wurda-inscriptions

Issues are open for bug reports, reading corrections with published sources,
and schema feedback.

Outside pull requests will open after the v1 release. Once pull requests are
open, all commits must include a Developer Certificate of Origin (DCO) sign-off
(`git commit -s`).

## Ground rules

- Do not invent linguistic facts, readings, translations, dates, or find
  places. Every inscription field comes verbatim from the pinned official
  Rundata archive in `config/source.json`.
- Only the maintainer or an authorized reviewer listed in `reviewers.yaml` may
  set `basis: "reviewed"`, `by`, and `date` on a link.
- Keep `proposed` links separate from `accepted` links. Proposed links are
  never released into a pack.
- Data files in this repository are licensed under ODbL 1.0 and DbCL 1.0.
  Scripts under `scripts/` are licensed under MPL-2.0 and carry an SPDX
  header.
- Always credit and link the Scandinavian Runic-text Database when reusing its
  data, and never call this derived corpus by that database's name.
- Documentation and code comments are written in plain English without em
  dashes.
