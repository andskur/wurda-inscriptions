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

## Medieval rune conventions and Maeshowe (`bskr_rdm.pdf` pp. 3 and 5)

Reading pages 3 and 5 of Rundata's `bskr_rdm.pdf` as images (text extraction drops the
runic glyphs) shows that Maeshowe (`Or Barnes*`) does not swap `o` and `ø`:

- `o` is drawn `ᚮ` (`U+16AE`), as in other medieval inscriptions.
- `ô` is drawn `ᚯ` (`U+16AF`).
- `ø` is a special form of `ᚯ` with three strokes. Because the Unicode Runic block
  (`U+16A0` to `U+16FF`) has no separate character for that sign, the engine draws `ᚯ`
  and prints a note under the runes stating that the carved sign has three strokes.

For regional `s`/`y` shapes, `bskr_rdm.pdf` only names "Norwegian" (`N`). Greenland
(`GR`, 100 medieval records) and Iceland (`IS`, 46 records) use `Y` (`ᚤ`), which
`bskr_rdm.pdf` p. 5 defines strictly for Norwegian medieval runes, confirming that
Rundata follows the Norwegian convention for `GR` and `IS`. `Or` (non-Maeshowe) also
follows Norwegian. For `FR` (7), `Sh` (3), `IM` (2), `IR` (0), `Sc` (8), and `E` (6),
`c`, `Y`, and `R` do not occur in Rundata's medieval records; both the engine and
`scripts/eval_medieval_runes.py` use the Norwegian convention consistently, and the
engine adds a note under the runes explaining that the source does not specify whether
Norwegian or Danish/Swedish shapes were used for `s` and `y`.

## Dating precision for Rundata abbreviations

`bskr_rdm.pdf` does not define numeric cutoffs for `b` (*början*, beginning),
`m` (*mitten*, middle), or `s` (*slutet*, end) of a century. `scripts/import_viking_age.py`
(shared by the medieval and Gotland importers) splits a century into thirds:
early = `C00..C33`, mid = `C34..C66`, late = `C67..C99`; first and second halves are
`C00..C49` and `C50..C99`; single approximate years (`ca 1200`, `omkr. 1000`) yield
`(year, year)`. CLI and web views always display Rundata's wording alongside the years.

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
photos, Viking Age inscriptions one. Medieval inscriptions are in packs now,
but the collection has no photos or photo links for them yet.

## Wikimedia Commons photos and collection hosting

Wikimedia Commons photos are copied into the collection (downloaded as
thumbnails and converted to WebP) rather than loaded from Wikimedia. Six small
pictures still load directly from Wikimedia because Wikimedia only serves their
full-size files: Düwel/Gebühr1981;168, Öl 7, U 933, U 938, U 939 and U 940. The
collection is published as a GitHub pre-release.
