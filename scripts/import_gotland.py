#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Import the medieval and undated inscriptions of Gotland from official Rundata 3.1 (srd2014.zip).

Selects the records with the signature `G` whose Period/Datering starts with `M` or is `?`.
Gotland's Viking Age and Proto-Norse records are in the other two corpora. Rundata's text,
signs, sections and readings are kept verbatim.

Rundata normalises Gotland's inscriptions twice: to Old West Norse (FVN) and to the
language of the island (FORNSPR). Its files are aligned word by word, so each carved word
keeps the FVN word at the same position, when a section has the same number of words in both.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import pathlib
import re
import sys
import zipfile
from typing import Any

import import_rundata as imp
import import_viking_age as imp_v

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = "gotland-medieval.json"
SIGNATURE = "G"
PERIOD_M_RE = re.compile(r"^M\b")
UNDATED = "?"
SEPARATORS = r"\s·:×¤'+÷¶|"
CARVED_WORD_RE = re.compile(rf"[^{SEPARATORS}]+")
BRACKETS_ONLY_RE = re.compile(r"^[()\[\]]+$")


def is_medieval_or_undated_gotland(signum: str, period: str) -> bool:
    """Whether a Rundata row is a medieval or undated inscription from Gotland."""
    return signum.split()[:1] == [SIGNATURE] and (period == UNDATED or bool(PERIOD_M_RE.match(period)))


def parse_dating(text: str) -> tuple[str, int | None, int | None, str | None]:
    """Period code, years and basis of a medieval dating or of `?`."""
    if text == UNDATED:
        return "undated", None, None, None
    _, year_from, year_to, basis = imp_v.parse_viking_dating(text)
    period = "medieval_uncertain" if text.startswith("M?") else "medieval"
    return period, year_from, year_to, basis


def section_bodies(text: str) -> list[tuple[str, int, int]]:
    """Section labels with their character ranges."""
    matches = list(imp_v.SEC_RE.finditer(text))
    if not matches:
        return [("A", 0, len(text))]
    ends = [m.start() for m in matches[1:]] + [len(text)]
    return [(f"§{m.group(1)}", m.end(), end) for m, end in zip(matches, ends)]


def carved_words(text: str, start: int, end: int) -> list[tuple[int, int, str]]:
    """Every word position of a section, damaged places (`...`) included."""
    return [
        (m.start(), m.end(), m.group(0))
        for m in CARVED_WORD_RE.finditer(text, start, end)
        if not BRACKETS_ONLY_RE.match(m.group(0))
    ]


def align(translit: str, reading: str) -> dict[int, str]:
    """Map the start of each carved word to the word at the same position of `reading`.

    Sections are aligned one by one. A section whose word counts differ stays unaligned.
    """
    carved = section_bodies(translit)
    read = section_bodies(reading)
    if [c[0] for c in carved] != [r[0] for r in read]:
        return {}
    out: dict[int, str] = {}
    for (_, cs, ce), (_, rs, re_) in zip(carved, read):
        words = carved_words(translit, cs, ce)
        normalised = reading[rs:re_].split()
        if len(words) == len(normalised):
            out.update({w[0]: n for w, n in zip(words, normalised)})
    return out


def tokenise(translit: str, fvn: str) -> list[dict[str, Any]]:
    """Carved words with byte spans and their FVN words."""
    aligned = align(translit, fvn)
    tokens: list[dict[str, Any]] = []
    for label, start, end in section_bodies(translit):
        for cs, ce, raw in carved_words(translit, start, end):
            if re.fullmatch(r"[-?.()\[\]°¬]+", raw):
                continue
            word, is_name = imp_v.strip_fvn_word(aligned[cs]) if cs in aligned else (None, False)
            if raw.startswith("{") and raw.endswith("}"):
                reason = "latin_script"
            elif re.search(r"[-?/]|\.\.\.", raw):
                reason = "uncertain_reading"
            else:
                reason = "unmatched_pending"
            tokens.append(
                {
                    "index": len(tokens),
                    "section": label,
                    "raw": raw,
                    "span": {
                        "start": len(translit[:cs].encode("utf-8")),
                        "end": len(translit[:ce].encode("utf-8")),
                    },
                    "normalised": re.sub(r"[\^()\[\]]", "", raw) or None,
                    "fvn": word,
                    "is_name": is_name,
                    "links": [],
                    "unlinked_reason": reason,
                }
            )
    return tokens


def parse_sections(dating: str, translit: str) -> list[dict[str, Any]]:
    """Sections as in the Viking Age corpus, with the period of the inscription."""
    period = "undated" if dating == UNDATED else "medieval"
    return [{**s, "period": period} for s in imp_v.parse_viking_sections("V", translit)]


def import_gotland(zip_path: pathlib.Path, root: pathlib.Path = ROOT) -> dict[str, Any]:
    cfg = json.loads((root / "config" / CONFIG).read_text(encoding="utf-8"))
    vocab = imp.load_vocabulary(root / "data" / "vocabulary-sv-en.tsv")
    raw = zip_path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != cfg["sha256"]:
        raise ValueError(f"archive SHA-256 mismatch: got {actual_sha}, expected {cfg['sha256']}")
    source_block = {
        "database": cfg["database"],
        "version": cfg["version"],
        "archive": cfg["archive"],
        "sha256": cfg["sha256"],
        "downloaded": cfg["downloaded"],
        "url": cfg["official_url"],
        "licence": cfg["licence"],
    }

    import xlrd  # lazy import

    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        sheet = xlrd.open_workbook(file_contents=zf.read("RUNDATA.xls")).sheet_by_index(0)
        headers = sheet.row_values(0)
        texts = {
            name: [
                line
                for line in zf.read(name).decode("utf-8-sig").splitlines()
                if line.strip() and not line.startswith("!")
            ]
            for name in ("RUNTEXT", "FORNSPR", "FVN", "ENGLISH")
        }
    if any(len(lines) != sheet.nrows - 1 for lines in texts.values()):
        raise ValueError("row count mismatch between RUNDATA.xls and text files")

    out_dir = root / cfg["inscriptions_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    for existing in out_dir.glob("*.json"):
        existing.unlink()

    taken = {p.stem for d in ("inscriptions", "inscriptions-viking") for p in (root / d).glob("*.json")}
    omitted: list[tuple[str, str, str]] = []
    untranslated: collections.Counter[tuple[str, str]] = collections.Counter()
    counts: collections.Counter[str] = collections.Counter()

    for i in range(1, sheet.nrows):
        row = dict(zip(headers, sheet.row_values(i)))
        sig = str(row["Signum"]).strip()
        per = str(row["Period/Datering"]).strip()
        if sig.split()[:1] != [SIGNATURE]:
            continue
        counts["gotland"] += 1
        if not is_medieval_or_undated_gotland(sig, per):
            base, _ = imp.split_signum_and_flags(sig)
            if imp.slugify_signum(base) not in taken:
                omitted.append((sig, per or "(none)", "no_period_or_younger"))
            continue
        counts["selected"] += 1
        counts["undated"] += per == UNDATED
        body = {name: imp.strip_signum_prefix(lines[i - 1], sig) for name, lines in texts.items()}
        translit = body["RUNTEXT"]
        if not re.search(r"[^\s.\[\]()°¬?§A-Z-]", translit):
            omitted.append((sig, per, "no_readable_runes"))
            continue
        base_sig, lost = imp.split_signum_and_flags(sig)
        rec_id = imp.slugify_signum(base_sig)
        if rec_id in taken:
            omitted.append((sig, per, f"duplicate_id:{rec_id}"))
            continue
        taken.add(rec_id)

        period, year_from, year_to, basis = parse_dating(per)
        readings = [
            {
                "kind": kind,
                "language_label": label,
                "text": body[name],
                "source": {"database": cfg["database"], "file": name, "signum": sig},
            }
            for kind, name, label in (
                ("fornspr", "FORNSPR", "Old Gutnish (Rundata)"),
                ("fvn", "FVN", "Old West Norse (FVN)"),
                ("english", "ENGLISH", "English translation (Rundata)"),
            )
            if body[name] and body[name] != "°"
        ]
        tokens = tokenise(translit, body["FVN"])
        counts["tokens"] += len(tokens)
        counts["with_fvn"] += sum(t["fvn"] is not None for t in tokens)
        counts["names"] += sum(t["is_name"] for t in tokens)

        obj: dict[str, Any] = {}
        for column, key, sv, en, category in (
            ("Föremål", "type", "object_type_sv", "object_type_en", "object_type"),
            ("Materialtyp", "material_type", "material_type_sv", "material_type_en", "material_type"),
            ("Material", "material", "material_sv", "material_en", "material"),
        ):
            value = imp.clean_opt(row[column])
            obj[key] = value
            obj[sv] = value
            obj[en] = vocab.get((category, value)) if value else None
            if value and obj[en] is None:
                untranslated[(category, value)] += 1
        obj["find_place"] = {
            "place": imp.clean_opt(row["Plats"]),
            "parish": imp.clean_opt(row["Socken"]),
            "district": imp.clean_opt(row["Härad"]),
            "municipality": imp.clean_opt(row["Kommun"]),
            "country": "SE",
        }
        obj["current_location"] = imp.clean_opt(row["Placering"])
        obj["lost"] = lost

        record = {
            "format_version": 1,
            "id": rec_id,
            "signum": base_sig,
            "rundata_signum": sig,
            "other_signa": imp.extract_other_signa(
                str(row.get("Alternativt signum", "")), str(row.get("Referens", "")), sig
            ),
            "object": obj,
            "dating": {
                "text": per,
                "period": period,
                "year_from": year_from,
                "year_to": year_to,
                "basis": basis,
            },
            "inscription": {
                "transliteration": translit,
                "ornamental": False,
                "sections": parse_sections(per, translit),
                "rune_variant": None,
                "rune_types_raw": imp.clean_opt(row["Runtyper"]),
                "style": imp.clean_opt(row["Stilgruppering"]),
            },
            "readings": readings,
            "tokens": tokens,
            "source": source_block,
        }
        (out_dir / f"{rec_id}.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        counts["written"] += 1

    write_report(root / "reports" / "import-gotland.md", cfg, counts, omitted, untranslated)
    return {**counts, "omitted": len(omitted), "untranslated_terms": len(untranslated)}


def write_report(
    path: pathlib.Path,
    cfg: dict[str, Any],
    counts: collections.Counter[str],
    omitted: list[tuple[str, str, str]],
    untranslated: collections.Counter[tuple[str, str]],
) -> None:
    lines = [
        "# Import Report: Medieval Gotland",
        "",
        f"Source archive: `{cfg['archive']}` (SHA-256 `{cfg['sha256']}`, {cfg['version']}, updated {cfg['updated']}).",
        "Records with the signature `G` whose `Period/Datering` starts with `M` or is `?`.",
        "Gotland's older records are in `inscriptions/` and `inscriptions-viking/`.",
        "",
        f"- Records from Gotland in `RUNDATA.xls`: {counts['gotland']}",
        f"- Dated to the Middle Ages: {counts['selected'] - counts['undated']}",
        f"- Undated: {counts['undated']}",
        f"- Written to `{cfg['inscriptions_dir']}/`: {counts['written']}",
        f"- Carved words: {counts['tokens']}",
        f"- With the `FVN` word at the same position: {counts['with_fvn']}",
        f"- Marked as names in `FVN`: {counts['names']}",
        "",
        "## Left out",
        "",
        "Records without a readable rune, and records from Gotland that are in none of the three corpora.",
        "",
        "| Signum | Period/Datering | Reason |",
        "| --- | --- | --- |",
        *(f"| `{s}` | {p} | `{r}` |" for s, p, r in omitted),
        "",
        "## Swedish terms without a sourced translation",
        "",
        "The records keep the Swedish term and have `null` in `*_en`.",
        "",
        "| Category | Swedish term | Count |",
        "| --- | --- | --- |",
        *(
            f"| `{c}` | {sv} | {n} |"
            for (c, sv), n in sorted(untranslated.items(), key=lambda x: (-x[1], x[0]))
        ),
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=pathlib.Path, help="Path to official srd2014.zip")
    args = parser.parse_args(argv)
    print(json.dumps(import_gotland(args.archive), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
