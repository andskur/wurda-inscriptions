# Wurda Inscriptions Corpus

The Wurda Inscriptions Corpus stores Scandinavian runic inscription records and their links to stable Wurda lexicon entry IDs. Signed releases include Proto-Norse `2026.12.20-1` (`Latest`), Viking Age `viking-age-2026.12.25-4` (`3,400` inscriptions), medieval `medieval-2026.12.25-4` (`2,462` inscriptions), and Gotland medieval `gotland-medieval-2026.12.25-4` (`302` inscriptions).

This corpus is based on the Scandinavian Runic-text Database (Samnordisk
runtextdatabas), Uppsala University:
https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas
(terms URL: http://www.nordiska.uu.se/forskn/samnord.htm). It is a modified,
filtered subset with added lexicon links and is **not** the Scandinavian
Runic-text Database itself.

## Licences

- **Database and contents** (`inscriptions/`, `reports/`): Open Data Commons
  Open Database License (ODbL) 1.0 and Database Contents License (DbCL) 1.0.
  See [LICENSE](LICENSE) and [ATTRIBUTION.md](ATTRIBUTION.md).
- **Scripts** (`scripts/`): Mozilla Public License 2.0 (MPL-2.0). See
  [LICENSE-MPL-2.0](LICENSE-MPL-2.0).
- **Lexicon data separation**: The Proto-Germanic lexicon remains in
  `wurda-lexicon-data` under CC BY-SA 4.0. This repository stores only links
  from inscription tokens to lexicon IDs.

## Scope and decisions

- **Source**: Official Rundata 3.1 text files (`srd2014.zip`, updated
  `2018-01-19`, SHA-256 pinned in [config/source.json](config/source.json)).
  No other database and no hand-entered finds. Continental, Gothic, and
  Anglo-Frisian finds are out of scope.
- **Compounds**: Entry occurrences inside a compound or dithematic name count
  as attested. Every link records `kind: "direct"` or `kind: "compound"` along
  with the full carved/normalised inscription word.
- **Acceptance policy**: Links where Wiktionary (unstarred Proto-Norse runic
  descendant) and Rundata (normalised transliteration token) agree are accepted
  automatically with `basis: "sources_agree"` and both sources cited. Every
  other link is stored with `status: "proposed"` for maintainer review and is
  never released into a pack until marked `reviewed` by an authorized reviewer
  in [reviewers.yaml](reviewers.yaml).

## Repository layout

- [config/source.json](config/source.json): Pinned official Rundata 3.1
  archive metadata, SHA-256 checksum, download date, and attribution wording.
- [schemas/inscription.schema.json](schemas/inscription.schema.json): Draft
  2020-12 JSON Schema for inscription records.
- [schemas/points.schema.json](schemas/points.schema.json): Draft 2020-12 JSON
  Schema for `points.json`.
- [schemas/facets.schema.json](schemas/facets.schema.json): Draft 2020-12 JSON
  Schema for `facets.json`.
- [schemas/reviewers.schema.json](schemas/reviewers.schema.json): Draft
  2020-12 JSON Schema for `reviewers.yaml`.
- [reviewers.yaml](reviewers.yaml): Authorized reviewer registry for
  `basis: "reviewed"` links.
- `inscriptions/`: One JSON file per inscription (`<id>.json`).
- `inscriptions-viking/`: Viking Age inscriptions, in the same form.
- `inscriptions-medieval/`: Medieval and undated inscriptions from outside Gotland, in
  the same form ([config/medieval.json](config/medieval.json)).
- `inscriptions-gotland/`: Medieval and undated inscriptions from Gotland, in the same form
  ([config/gotland-medieval.json](config/gotland-medieval.json)).
- [data/gotland-words.tsv](data/gotland-words.tsv): Which Old Norse dictionary
  word stands behind each normalised word on Gotland's inscriptions.
- [data/wikidata-places.csv](data/wikidata-places.csv): Verified Wikidata
  (CC0) town, village, parish, church, or site coordinates (`origin: 3`) for
  finds missing coordinates in `srd2014.zip`.
- [photos/](photos/README.md): List of openly licensed photos of inscriptions,
  for all Wurda corpora.
- `scripts/`: Deterministic validation, import, normalisation, points building,
  and linking scripts (MPL-2.0).
- `reports/`: Import and linking reports (created by the importer and linker).

## Validation

Run schema validation and unit tests locally:

```sh
python3 scripts/validate.py
python3 -m unittest discover -s scripts -p 'test_*.py'
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for ground rules.
