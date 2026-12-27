# Inscription photos

This folder lists openly licensed photos of inscriptions. It holds text only. `scripts/build_photos.py` downloads the pictures and builds the photo collection that the web app, the command line tool and the Swift package read.

The list covers every Wurda corpus, not only the Scandinavian one, because inscription IDs are unique across the corpora.

How many photos there are depends on the country. Most early and Viking Age finds have one. For the medieval finds and Gotland, the Swedish and Danish archives are open, so most finds from Sweden, Gotland, Denmark and Greenland have a photo or an old drawing, and so do most of the Maeshowe inscriptions in Orkney. Most medieval finds from Norway have only a link, because their museums do not publish photos that we may copy.

## Files

- `photos.jsonl`: one line per photo, sorted by inscription and then by `order`. The fields are described in `schemas/photo.schema.json`.
- `links.jsonl`: one line per inscription that has no open photo here but has pictures on another site. The fields are described in `schemas/photo-link.schema.json`.

## Which photos are allowed

- The source itself must state one of these licences for that picture: public domain, CC0, CC BY or CC BY-SA. Licences with NC or ND, "all rights reserved" and "no known rights" are not accepted.
- Each line names the creator and the institution as the source writes them, and links to the page of that picture.
- `matched_by` says why we think the picture shows this inscription:
  - `source_record_link`: the source links the picture to the Rundata record, or names its signum in a field made for it, as the Swedish History Museum ("Runsignum") and the Swedish National Heritage Board do.
  - `museum_number`: the museum number of the object is the one in the corpus.
  - `title_and_place`: the title or description names the object and the find place, or gives the signum.
  - `commons_category`: the picture is in the Wikimedia Commons category of this inscription.
  - `file_name`: the file name gives the signum.
- When a picture shows several inscriptions, `also_shows` lists the others.
- `kind` is `drawing` for drawings, prints and tracings, and `copy` for photos of a modern copy.

Many pictures of the Swedish National Heritage Board are archive sheets with several mounted photos. `crop` cuts one photo out of the sheet. The four numbers are left, top, width and height in pixels of the full picture. Creators named for the whole sheet are credited for the photo.

## Pictures from Wikimedia Commons

For Wikimedia Commons, `source_image` is a thumbnail in one of Wikimedia's standard sizes, at most 960 pixels wide, on `thumb.wikimedia.org`. Wikimedia's servers let our build machine download thumbnails slowly but refuse the full-size files. The build script therefore asks for one Wikimedia picture at a time and pauses after each one. Wikimedia can make a thumbnail again, which changes its SHA-256. Look at the new picture before you update the value.

Six pictures are so small that Wikimedia only has the full-size file, so they are not copied. Their lines have `remote`, the address, width and height of the file, and no `source_sha256`. The apps load these six straight from Wikimedia, which [allows this](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/technical) but does not recommend it, because anyone can change, rename or delete a file there. The six are Düwel/Gebühr1981;168, Öl 7, U 933, U 938, U 939 and U 940.

These pictures were chosen by their Commons description, category, file name, author and licence. Every copied one was then looked at, to see that it shows an inscription and has the right `kind`. The six that are not copied have not been looked at.

## Commands

```sh
python3 scripts/photos.py
python3 scripts/build_photos.py --out OUT --cache CACHE --version 2026.12.25-1
```

The first command checks both lists. The second needs Pillow. It checks the SHA-256 of every download, crops, scales the longer side to at most 1,000 pixels, and writes WebP files, `photos.json`, `CREDITS.md` and `SHA256SUMS`.

It also writes `thumbs/<inscription>.webp`, a square of 160 x 160 pixels for the rows of a list. It shows the middle of the first copied photo of the inscription. In `photos.json`, `thumb` gives its file, size and SHA-256, or is null when no picture is copied. It keeps the credit and licence of the photo it was made from.

## Licence of the list

The code is MPL-2.0. The photos are not covered by the ODbL licence of the inscription data. Each picture keeps its own licence, and the collection must be shared with `CREDITS.md`.
