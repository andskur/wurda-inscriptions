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

## Medieval inscriptions from Gotland

Gotland has 420 records in Rundata: 306 are medieval and 6 are undated. They show how
Old Gutnish was carved, so they are a corpus of their own
(`inscriptions-gotland/`). `reports/import-gotland.md` lists what was left out.

The Viking Age importer aligns a section only if it has no damaged words that
are missing on one side. Rundata's files are aligned word by word, damaged
places (`...`) included, so `scripts/import_gotland.py` counts those too and
aligns more sections.

Links do not come from a lookup of the form alone. Rundata's `sál` (soul) is also
a form of `salr` (hall), `hér` (here) of `herr` (army), and `biðið` (pray) of
`bíða` (wait). `data/gotland-words.tsv` names the entry for each word instead.
Its lines were compared with Rundata's English translation, and a word that
stays open is not in it. The basis of these links is `translated_word_list`.
The list was made by an agent and not reviewed by a person.

A random sample of 200 of the first 1,352 links was read against the translation, and
no wrong link was found (`reports/links-gotland-sample.md`).

`data/viking-words.tsv` covers the Viking Age stones of all Scandinavia. Where both
lists have a word on a stone from Gotland they name the same entry, and
`data/gotland-words.tsv` adds the rest. `why` in a link names its list. *Sinn*
("his") goes to the entry from Zoëga (`non/sinn-4`) and *sem* ("as") to the one
from Wiktionary (`non/sem-1`), as in the other two lists, so that a word is not
counted in two places.
*Ný* on G 170 stays without a link: the dictionary has only "the new or waxing
moon", and Rundata translates "seven nights after New [Year]".

Medieval runes have signs of their own (for e, g, d, p, y and others), so these
records are drawn in medieval runes and never in the Younger Futhark.

The same change filled in fields of existing Viking Age records that were empty. The
records from Gotland gained normalised words (`fvn`) from Rundata's FVN file, and
`is_name` for words that Rundata writes with a capital letter (as *Guð* on G 114).
Eleven records from other places (such as DR 201 and N 235) gained an English name of
the object or the material, because the vocabulary above grew.
