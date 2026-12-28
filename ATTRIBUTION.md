# Attribution

This repository contains the Wurda Inscriptions Corpus. It is **not** the
Samnordisk runtextdatabas / Scandinavian Runic-text Database. It is a derived
corpus based on the Scandinavian Runic-text Database (Samnordisk
runtextdatabas), Uppsala University.

## Primary source: Scandinavian Runic-text Database (Rundata)

- Name: Samnordisk runtextdatabas (Scandinavian Runic-text Database), Uppsala
  University, Department of Scandinavian Languages (Uppsala runforum)
- Official project page:
  https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas
- Legacy URL named in the database's terms of use:
  http://www.nordiska.uu.se/forskn/samnord.htm
- Version used: Rundata 3.1 (`srd2014.zip`), last updated `2018-01-19`
- Official archive download URL:
  https://www.runforum.nordiska.uu.se/filer/srd2014.zip
- Archive SHA-256:
  `7ca23e9ef9355581bacb7dcffe00bf19bbfd67c1f4d4225291b1f0c1f5c3ed2b`
- Download date: `2026-12-19`
- Licence: Open Data Commons Open Database License (ODbL) 1.0
  (http://opendatacommons.org/licenses/odbl/1.0/) for the database, and Open
  Data Commons Database Contents License (DbCL) 1.0
  (http://opendatacommons.org/licenses/dbcl/1.0/) for its contents.

Additional terms stated on the official Uppsala University project page:

1. Anyone using the database or a modified version of it in their own
   application must notify Uppsala runforum (`runforum@nordiska.uu.se`).
2. Modified versions of the database must not be called "Samnordisk
   runtextdatabas" or "Scandinavian runic-text Database", and must clearly
   state that they are based on Samnordisk runtextdatabas.
3. Every time information from the database is quoted or otherwise used, it
   must be credited by name with a link to its web page
   (`www.nordiska.uu.se/forskn/samnord.htm`, which redirects to the current
   official page above).

All inscription records come strictly from the pinned official `srd2014.zip`
archive. No third-party copy of Rundata (such as `rundata-net` or
`rundata.info`) is used for inscription texts, readings, or metadata.

## Find-place coordinates (`points.json`)

Map coordinates published in `points-*` pre-releases (`points.json`, licensed
under ODbL 1.0 and DbCL 1.0) combine three sources:

1. `origin: 0` (official): original find-place coordinates from the column
   "Koordinater" in `RUNDATA.xls` inside the pinned `srd2014.zip` archive.
   Swedish RT90 2.5 gon V values are converted to WGS 84. The column
   "Nuv. koord." (present location) is never used.
2. `origin: 1` ([rundata-net](https://github.com/Snorresk/rundata-net)):
   original find-place coordinates (`latitude` and `longitude`) read from
   `rundatanet/static/runes/runes.sqlite3` only for finds that have no
   coordinates in `srd2014.zip` (mostly in Norway). Each point is checked
   against the country and, where known, the province or district of the find;
   points that do not fit are left out.
3. `origin: 2` (placed by hand): ten approximate village or parish positions
   where the source archives have no coordinates or place the find far from
   the named parish.

The official archive leaves out coordinates for most Norwegian, Greenlandic,
Icelandic, and Faroese finds in `srd2014.zip`. Reading only those missing
find-place points from `rundata-net` lets the map show them without altering
any inscription record.

## Cross-linking source: English Wiktionary via Wiktextract

Auto-accepted links (`basis: "sources_agree"`) compare normalised Rundata
tokens against unstarred Proto-Norse (`gmq-pro`) runic terms listed under
descendants in the released Wurda Proto-Germanic lexicon pack (`2026.10.01-1`),
which is derived from English Wiktionary via Wiktextract (`kaikki.org`):

- Source dump date: `2026-10-01`
- Wurda lexicon release: `2026.10.01-1`
  (`https://github.com/andskur/wurda-lexicon-data/releases/tag/2026.10.01-1`)
- Licence of Wiktionary and `wurda-lexicon-data`: CC BY-SA 4.0

Lexicon data remains strictly in `wurda-lexicon-data` under CC BY-SA 4.0. This
repository stores only the links from inscription tokens to lexicon entry IDs
and cites both the Rundata record and the Wiktionary page (with dump date) on
every accepted link.

## Inscription photos

`photos/` lists openly licensed photos from these sources:

- Swedish National Heritage Board (Riksantikvarieämbetet), <https://pub.raa.se/>
- Swedish History Museum (Historiska museet), <https://samlingar.shm.se/>
- National Museum of Denmark (Nationalmuseet), <https://samlinger.natmus.dk/>
- Wikimedia Commons, <https://commons.wikimedia.org/>

Each photo has its own licence and creator, recorded in `photos/photos.jsonl`.
The photo collection carries them in `CREDITS.md` and `photos.json`. The photos
are a separate collection and are not part of the ODbL inscriptions pack.

## Code licence

Scripts under `scripts/` are licensed under the Mozilla Public License 2.0
(`LICENSE-MPL-2.0`).
