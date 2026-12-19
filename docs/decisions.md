# Design Decisions

## Fields absent from Rundata 3.1

This corpus imports exclusively from the official Scandinavian Runic-text Database
(`srd2014.zip`, Rundata 3.1). Rundata provides standard transliterations,
normalisations, translations, dating text, object metadata, and signa. It does
not provide:

- Unicode runic characters as carved (`Line.runes`),
- paleographic variant shape identifiers (`Line.letter_ids`),
- reading direction per line (`Line.direction`),
- structured lost or uncertain rune spans separate from inline transliteration
  markup (`Line.damage`), or
- per-reading scholar attribution (`Reading.scholar`).

All five fields are included in `schemas/inscription.schema.json` as optional
nullable properties. Records imported from Rundata set them explicitly to `null`
rather than inventing values or silently dropping the fields. If a future
licensed source supplies them, records can populate them without a breaking
schema change.

## Dating basis extraction

Rundata stores dating references inside `dating.text`, for example
`U ca 160 (Imer 2007)`. `Dating.basis` captures the parenthetical citation as a
separate optional nullable field while keeping `dating.text` verbatim. When a
record's dating text carries no parenthetical citation, `dating.basis` is `null`.

## Empty reviewer registry

`reviewers.yaml` starts empty (`reviewers: {}`). Entries are added only by the
maintainer or a contributor with explicit consent. Any link with
`basis: "reviewed"` must reference a key present in `reviewers.yaml`, so no
reviewed link can be validated or released until the reviewer registry contains
an approved entry.
