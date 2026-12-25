# Inscription photos

This folder lists openly licensed photos of inscriptions. It holds text only. `scripts/build_photos.py` downloads the pictures and builds the photo collection that the web app, the command line tool and the Swift package read.

The list covers every Wurda corpus, not only the Scandinavian one, because inscription IDs are unique across the corpora.

## Files

- `photos.jsonl`: one line per photo, sorted by inscription and then by `order`. The fields are described in `schemas/photo.schema.json`.
- `links.jsonl`: one line per inscription that has no open photo here but has pictures on another site. The fields are described in `schemas/photo-link.schema.json`.

## Which photos are allowed

- The source itself must state one of these licences for that picture: public domain, CC0, CC BY or CC BY-SA. Licences with NC or ND, "all rights reserved" and "no known rights" are not accepted.
- Each line names the creator and the institution as the source writes them, and links to the page of that picture.
- `matched_by` says why we think the picture shows this inscription:
  - `source_record_link`: the source links the picture to the Rundata record.
  - `museum_number`: the museum number of the object is the one in the corpus.
  - `title_and_place`: the title or description names the object and the find place, or gives the signum.
  - `commons_category`: the picture is in the Wikimedia Commons category of this inscription.
  - `file_name`: the file name gives the signum.
- When a picture shows several inscriptions, `also_shows` lists the others.
- `kind` is `drawing` for drawings, prints and tracings, and `copy` for photos of a modern copy.

Many pictures of the Swedish National Heritage Board are archive sheets with several mounted photos. `crop` cuts one photo out of the sheet. The four numbers are left, top, width and height in pixels of the full picture. Creators named for the whole sheet are credited for the photo.

## Pictures that are not copied

Wikimedia's servers allow our build machine only slow downloads of thumbnails and refuse the full-size files, so for now the pictures from Wikimedia Commons are not part of the collection. Their lines have `remote`, the address, width and height of a thumbnail in one of Wikimedia's standard sizes (on `thumb.wikimedia.org`, as its own file pages link it), and no `source_sha256`. The apps load these pictures straight from Wikimedia, which [allows this](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/technical) but does not recommend it, because anyone can change, rename or delete a file there.

These pictures were chosen by their Commons description, category, file name, author and licence. Nobody has compared them with the inscription by eye yet. Files whose description left a doubt were left out.

## Commands

```sh
python3 scripts/photos.py
python3 scripts/build_photos.py --out OUT --cache CACHE --version 2026.12.25-1
```

The first command checks both lists. The second needs Pillow. It checks the SHA-256 of every download, crops, scales the longer side to at most 1,000 pixels, and writes WebP files, `photos.json`, `CREDITS.md` and `SHA256SUMS`.

## Licence of the list

The code is MPL-2.0. The photos are not covered by the ODbL licence of the inscription data. Each picture keeps its own licence, and the collection must be shared with `CREDITS.md`.
