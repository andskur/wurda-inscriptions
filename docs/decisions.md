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

## Swedish-to-English object and material vocabulary

Rundata 3.1 stores `Föremål`, `Materialtyp`, and `Material` in Swedish.
`data/vocabulary-sv-en.tsv` maps every non-null corpus value across the three
categories (`object_type`, `material_type`, and `material`) to its plain
English dictionary translation. Compound phrases stay structured
(`fragment av X` becomes `fragment of X`, and `C-typ` becomes `C-type`).
Translations are written independently from standard Swedish dictionaries and
are not copied from third-party websites or modified copies of Rundata.

Keying by `(category, sv)` disambiguates homonyms such as `ask` (`box` as an
`object_type` and `ash` as a wood `material`). Each inscription JSON keeps
`type`, `material_type`, and `material` verbatim alongside the additive
`object_type_sv`, `object_type_en`, `material_type_sv`, `material_type_en`,
`material_sv`, and `material_en` fields. Both `scripts/import_rundata.py` and
`scripts/validate.py` enforce complete coverage so an untranslated term fails
validation immediately.

## Wikimedia Commons photos are loaded from Wikimedia for now

Wikimedia refuses our automated downloads, so these photos are listed with their
address instead of being copied. This is meant to be temporary: the pictures can
change or disappear, they need a connection, and Wikimedia sees the address of
every visitor who opens such a page. When downloads are allowed, the lines get a
`source_sha256` and lose `remote`.

## Openly licensed photos as a separate collection

The photo list lives here as text (`photos/photos.jsonl`), and the pictures are
built into a separate collection, not committed and not put into the
inscriptions pack. Photos have their own creators and licences, which must not
mix with the ODbL data, and pictures would make the pack many times larger.

One list covers all corpora, because inscription IDs are unique across them and
the apps then load one index. Only public domain, CC0, CC BY and CC BY-SA
pictures are accepted, as stated by the source for that picture. An inscription
without one gets a link to a site that shows it, when we know of one.

Early inscriptions (Proto-Norse, continental and Old English) get up to three
photos, Viking Age inscriptions one. Medieval inscriptions are left out until a
pack contains them.
