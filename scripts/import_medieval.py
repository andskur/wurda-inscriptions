#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Import medieval (non-Gotland) and undated inscriptions from Rundata 3.1 (srd2014.zip).

Selects records whose Period/Datering starts with `M` or equals `?`, strictly
excluding Gotland (`G `, handled by `gotland-medieval` on `old-gutnish`),
cross-references (`=`), ornament-only (`°`), post-medieval (`SENTIDA` / `¬`),
and any record already present in Proto-Norse or Viking Age.

Joins RUNTEXT, FORNSPR, FVN, and ENGLISH to RUNDATA.xls by normalized signum
(never by row index, since RUNTEXT has 4 more lines than RUNDATA.xls).
Tracks brace depth for `{ ... }` Latin-capital blocks so multi-word Latin
capital spans are marked `latin_script` and never linked or drawn as runes.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import pathlib
import re
import subprocess
import sys
import zipfile
from typing import Any

import import_rundata as imp
import import_viking_age as imp_v

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = "medieval.json"
SEPARATORS = r"\s·:×¤'+÷¶|"
CARVED_WORD_RE = re.compile(rf"[^{SEPARATORS}]+")
BRACKETS_ONLY_RE = re.compile(r"^[()\[\]{}]+$")

# Recognised Latin words/tokens for language classification (never linked to Old Norse).
LATIN_MARKERS = re.compile(
    r"\b(?:"
    r"ave|maria|gratia|grazia|plena|plina|dominus|tominus|domini|domino|tecum|tekum|"
    r"benedicta|benetikta|benedictus|benetiktus|mulieribus|fructus|fruktus|ventris|tui|"
    r"pater|noster|qui|es|in|caelis|celis|sanctificetur|nomen|tuum|adveniat|regnum|"
    r"hic|iacet|jacet|requiescat|pace|amen|ora|pro|nobis|miserere|mei|deus|dei|deo|"
    r"domine|christus|cristus|kristus|iesus|jesus|gesus|filii|filius|spiritus|sancti|sanctus|sancta|"
    r"pax|vobis|rex|iudaeorum|gloria|excelsis|alleluya|alleluia|ecce|agnus|mundi|"
    r"et|cum|tuo|salve|regina|mater|misericordiae|vita|dulcedo|spes|nostra|"
    r"fecit|scripsit|sculpsit|me\s+fecit|anno|domini|coniuro|vos|septem|sorores|"
    r"agla|tetragrammaton|emanuel|sabaoth|adonay|elohim|alpha|omega|vincit|uinkit|"
    r"imperat|regnat|omnipotens|verbum|caro|factum|est|principio|erat|secula|seculorum|"
    r"crucifixus|crucifixi|omnes|habitantes|manentes|loco|iste|ista|hoc|super|"
    r"kyrie|eleison|sator|arepo|tenet|opera|rotas|ego|sum|qui\s+sum"
    r")\b",
    re.IGNORECASE,
)

NORSE_MARKERS = re.compile(
    r"\b(?:"
    r"ek|mik|þik|hann|hon|þeir|þessi|þenna|þat|er|ok|auk|eptir|ept|fyrir|með|til|í|á|af|"
    r"guð|guði|guðs|sál|sálu|hjalpi|geymi|gerði|gørði|risti|reist|hjó|liggr|hvílir|"
    r"sonr|son|dóttir|bróðir|faðir|móðir|kona|maðr|konungr|kross|stein|rúnar|rúnir|"
    r"kristr|maría|heilagr|almátkum|lofs|dýrkunar|á|eign|átt|minn|sinn|sína|síns"
    r")\b",
    re.IGNORECASE,
)

FUTHARK_RE = re.compile(
    r"(?:fu[þp]o|fu[þp]ø|fu[þp]a|fu[þp]u|fþuork|abcdef|abcde|abctef|futhark)",
    re.IGNORECASE,
)


def parse_dating(text: str) -> tuple[str, int | None, int | None, str | None]:
    """Period code, years, and basis of a medieval or undated Rundata string."""
    t = text.strip()
    if t == "?":
        return "undated", None, None, None
    _, year_from, year_to, basis = imp_v.parse_viking_dating(t)
    period = "medieval_uncertain" if t.startswith("M?") else "medieval"
    return period, year_from, year_to, basis


def parse_medieval_sections(dating: str, translit: str) -> list[dict[str, Any]]:
    """Parse Rundata section labels, keeping verbatim text and variant groups."""
    matches = list(imp_v.SEC_RE.finditer(translit))
    default_period = "undated" if dating.strip() == "?" else "medieval"
    if not matches:
        raw_lines = [ln.strip() for ln in translit.split("¶") if ln.strip()] or [translit.strip()]
        return [
            {
                "label": "§A",
                "variant_group": None,
                "period": default_period,
                "lines": [{"index": idx, "text": ln} for idx, ln in enumerate(raw_lines)],
            }
        ]
    sections: list[dict[str, Any]] = []
    for i, m in enumerate(matches):
        lbl = f"§{m.group(1)}"
        end = matches[i + 1].start() if i + 1 < len(matches) else len(translit)
        body = translit[m.end() : end].strip()
        if not body:
            continue
        vg = m.group(1)[0] if m.group(1)[0] in ("P", "Q") else None
        raw_lines = [ln.strip() for ln in body.split("¶") if ln.strip()] or [body]
        sections.append(
            {
                "label": lbl,
                "variant_group": vg,
                "period": default_period,
                "lines": [{"index": idx, "text": ln} for idx, ln in enumerate(raw_lines)],
            }
        )
    return sections or [
        {
            "label": "§A",
            "variant_group": None,
            "period": default_period,
            "lines": [{"index": 0, "text": translit.strip()}],
        }
    ]


def load_text_by_signum(raw_bytes: bytes, known_signa: set[str]) -> dict[str, str]:
    """Map Rundata signum -> raw text body from a UTF-8 Rundata text file.

    Handles both normal signa (`N B184 M   text`) and semicolon signa whose
    text lines repeat the semicolon suffix (`DR EM85;422A M   85;422A M text`).
    """
    out: dict[str, str] = {}
    for line in raw_bytes.decode("utf-8").splitlines():
        if not line or line.startswith(("!", "\ufeff!")):
            continue
        toks = line.split()
        if not toks:
            continue
        matched: str | None = None
        body = ""
        for k in (4, 3, 2, 1):
            if len(toks) < k:
                continue
            cand = " ".join(toks[:k])
            if cand in known_signa:
                matched = cand
                # Find end of the k-th token in the original line to preserve spacing verbatim.
                pos = 0
                for t in toks[:k]:
                    idx = line.find(t, pos)
                    pos = idx + len(t)
                body = line[pos:].strip()
                break
        if matched is None:
            continue
        # Strip repeated semicolon suffix prefix Rundata places at start of body.
        body = strip_semicolon_repeat(body, matched)
        out[matched] = body
    return out


def strip_semicolon_repeat(body: str, sig: str) -> str:
    if ";" not in sig or not body:
        return body
    # Example sig="DR EM85;422A M", body="85;422A M as(s)ir"
    m = re.match(r"^[A-Za-zÅÄÖåäöÆØæø]+\s+[A-Za-z]+(\d+;.*)$", sig)
    if m:
        suffix = m.group(1)
        if body.startswith(suffix + " "):
            return body[len(suffix) + 1 :].strip()
        if body == suffix:
            return ""
    # Generic fallback: repeated substring after first space of token 2 up to end.
    parts = sig.split(None, 2)
    if len(parts) >= 2 and ";" in parts[1]:
        m2 = re.search(r"(\d+;.*)$", sig)
        if m2:
            suf = m2.group(1)
            if body.startswith(suf + " "):
                return body[len(suf) + 1 :].strip()
            if body == suf:
                return ""
    return body


def section_bodies(text: str) -> list[tuple[str, int, int]]:
    matches = list(imp_v.SEC_RE.finditer(text))
    if not matches:
        return [("§A", 0, len(text))]
    ends = [m.start() for m in matches[1:]] + [len(text)]
    return [(f"§{m.group(1)}", m.end(), end) for m, end in zip(matches, ends)]


def carved_words(text: str, start: int, end: int) -> list[tuple[int, int, str]]:
    return [
        (m.start(), m.end(), m.group(0))
        for m in CARVED_WORD_RE.finditer(text, start, end)
        if not BRACKETS_ONLY_RE.match(m.group(0))
    ]


def align_words(translit: str, reading: str) -> dict[int, str]:
    carved = section_bodies(translit)
    read = section_bodies(reading)
    if [c[0] for c in carved] != [r[0] for r in read]:
        return {}
    out: dict[int, str] = {}
    for (_, cs, ce), (_, rs, re_) in zip(carved, read):
        words = carved_words(translit, cs, ce)
        norm = reading[rs:re_].split()
        if len(words) == len(norm):
            out.update({w[0]: n for w, n in zip(words, norm)})
    return out


def classify_language(ovrigt: str, translit: str, fvn: str, english: str) -> str:
    """Classify an inscription as non, latin, mixed, or unknown from Rundata fields."""
    ovr_low = ovrigt.lower()
    # Strip brace blocks before counting Norse vs Latin words in body.
    no_braces = re.sub(r"\{[^}]*\}", " ", translit)
    fvn_clean = re.sub(r"§[A-Z]+|<[^>]*>|\{[^}]*\}", " ", fvn)
    en_clean = re.sub(r"§[A-Z]+|<[^>]*>", " ", english)

    latin_hits = len(LATIN_MARKERS.findall(fvn_clean)) + len(LATIN_MARKERS.findall(no_braces))
    norse_hits = len(NORSE_MARKERS.findall(fvn_clean))

    # In Rundata, FVN often leaves pure Latin inscriptions untranslated or in Latin with no Norse words.
    en_has_latin_note = bool(
        re.search(r"\b(?:latin|ave maria|pater noster|hic iacet|amen|requiescat)\b", en_clean, re.I)
    )
    ovr_has_latin = "latin" in ovr_low or bool(re.search(r"\blat\.", ovr_low))

    if latin_hits >= 2 and norse_hits == 0:
        return "latin"
    if (ovr_has_latin or en_has_latin_note) and norse_hits == 0 and fvn_clean.strip():
        return "latin"
    if latin_hits >= 1 and norse_hits == 0 and len(fvn_clean.split()) <= 4:
        # Short pure formula like "amen", "ave maria", "pax"
        if re.search(r"\b(?:ave|maria|amen|pater|noster|pax|agla|jesus|gesus|christus|cristus|dominus|tominus|benedicta|benetikta|sabaoth|adonay|emanuel|kyrie)\b", fvn_clean + " " + no_braces, re.I):
            return "latin"
    if latin_hits >= 1 and norse_hits >= 1:
        return "mixed"
    if ovr_has_latin and norse_hits >= 1:
        return "mixed"
    if norse_hits >= 1 or (fvn_clean.strip() and not re.fullmatch(r"[\s.…?-]+", fvn_clean)):
        return "non"
    return "unknown"


def tokenise_medieval(translit: str, fvn: str, language: str) -> list[dict[str, Any]]:
    aligned = align_words(translit, fvn)
    tokens: list[dict[str, Any]] = []
    brace_depth = 0
    for label, start, end in section_bodies(translit):
        for cs, ce, raw in carved_words(translit, start, end):
            opens = raw.count("{")
            closes = raw.count("}")
            in_latin_braces = brace_depth > 0 or opens > 0
            brace_depth = max(0, brace_depth + opens - closes)

            if re.fullmatch(r"[-?.()\[\]{}°¬]+", raw):
                continue

            word, is_name = imp_v.strip_fvn_word(aligned[cs]) if cs in aligned else (None, False)
            clean_norm = re.sub(r"[\^()\[\]{}]", "", raw) or None

            if in_latin_braces:
                reason = "latin_script"
            elif FUTHARK_RE.search(re.sub(r"[\^()\[\]]", "", raw)):
                reason = "futhark_row"
            elif raw.strip() in {"...", "…", "--"} or re.fullmatch(r"[.-]+", raw):
                reason = "lacuna"
            elif language == "latin":
                reason = "latin_text"
            elif language == "mixed" and word and LATIN_MARKERS.fullmatch(word):
                reason = "latin_text"
            elif re.search(r"[-?/]|\.\.\.|<|>", raw):
                reason = "uncertain_reading"
            elif word is None:
                reason = "unmatched_pending"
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
                    "normalised": clean_norm,
                    "fvn": word,
                    "is_name": is_name,
                    "links": [],
                    "unlinked_reason": reason,
                }
            )
    return tokens


def load_gotland_ids(root: pathlib.Path) -> set[str]:
    try:
        names = subprocess.check_output(
            ["git", "-C", str(root), "ls-tree", "--name-only", "origin/old-gutnish:inscriptions-gotland"],
            stderr=subprocess.DEVNULL,
        ).decode("utf-8").splitlines()
        return {n[:-5] for n in names if n.endswith(".json")}
    except subprocess.CalledProcessError:
        return set()


def parse_medieval_rune_variants(runtyper: str) -> list[str] | None:
    """Populate rune_variant ONLY where Rundata's Runtyper column explicitly names one."""
    if not runtyper:
        return None
    low = runtyper.lower()
    variants: list[str] = []
    if "långkvist" in low:
        variants.append("long-branch")
    if "kortkvist" in low:
        variants.append("short-twig")
    if "stavlösa" in low:
        variants.append("staveless")
    if "medeltida" in low:
        variants.append("medieval")
    return variants if variants else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=pathlib.Path, required=True)
    ap.add_argument("--repo", type=pathlib.Path, default=ROOT)
    ap.add_argument("--report", type=pathlib.Path, default=ROOT / "reports" / "import-medieval.md")
    args = ap.parse_args()

    import xlrd

    root = args.repo.resolve()
    cfg = json.loads((root / "config" / CONFIG).read_text(encoding="utf-8"))
    archive_sha = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    if archive_sha != cfg["sha256"]:
        print(f"ERROR: archive SHA-256 mismatch: {archive_sha} != {cfg['sha256']}", file=sys.stderr)
        return 1

    vocab = imp.load_vocabulary(root / "data" / "vocabulary-sv-en.tsv")
    out_dir = root / cfg["inscriptions_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.json"):
        old.unlink()

    pn_ids = {p.stem for p in (root / "inscriptions").glob("*.json")}
    vik_ids = {p.stem for p in (root / "inscriptions-viking").glob("*.json")}
    got_ids = load_gotland_ids(root)

    zf = zipfile.ZipFile(args.archive)
    wb = xlrd.open_workbook(file_contents=zf.read("RUNDATA.xls"))
    sh = wb.sheet_by_index(0)
    headers = [sh.cell_value(0, c) for c in range(sh.ncols)]
    rows = [dict(zip(headers, [sh.cell_value(i, c) for c in range(sh.ncols)])) for i in range(1, sh.nrows)]
    known_signa = {str(r["Signum"]).strip() for r in rows}

    rt_map = load_text_by_signum(zf.read("RUNTEXT"), known_signa)
    fn_map = load_text_by_signum(zf.read("FORNSPR"), known_signa)
    fv_map = load_text_by_signum(zf.read("FVN"), known_signa)
    en_map = load_text_by_signum(zf.read("ENGLISH"), known_signa)

    omitted: list[tuple[str, str, str]] = []
    lang_counts: collections.Counter[str] = collections.Counter()
    period_counts: collections.Counter[str] = collections.Counter()
    prefix_counts: collections.Counter[str] = collections.Counter()
    variant_counts: collections.Counter[str] = collections.Counter()
    untranslated: collections.Counter[tuple[str, str]] = collections.Counter()
    seen_ids: set[str] = set()
    written = 0
    total_tokens = 0
    latin_script_tokens = 0
    latin_text_tokens = 0
    futhark_tokens = 0

    for row in rows:
        sig = str(row["Signum"]).strip()
        per = str(row["Period/Datering"]).strip()
        if not (per.startswith("M") or per == "?"):
            continue
        if sig.startswith("G "):
            omitted.append((sig, per, "gotland_medieval_corpus"))
            continue

        tx = rt_map.get(sig, "").strip()
        ovrigt = str(row.get("Övrigt", "")).strip()
        if tx.startswith("="):
            omitted.append((sig, per, "cross_reference"))
            continue
        if not tx:
            omitted.append((sig, per, "empty_transliteration"))
            continue
        if tx in {"°", "(°)"}:
            omitted.append((sig, per, "ornamental_only"))
            continue
        if tx.startswith("¬") or "SENTIDA" in per.upper() or "SENTIDA" in tx.upper():
            omitted.append((sig, per, "post_medieval_sentida"))
            continue

        base_sig, lost = imp.split_signum_and_flags(sig)
        rec_id = imp.slugify_signum(base_sig)
        if rec_id in pn_ids:
            omitted.append((sig, per, f"already_in_proto_norse:{rec_id}"))
            continue
        if rec_id in vik_ids:
            omitted.append((sig, per, f"already_in_viking_age:{rec_id}"))
            continue
        if rec_id in got_ids:
            omitted.append((sig, per, f"already_in_gotland:{rec_id}"))
            continue
        if rec_id in seen_ids:
            omitted.append((sig, per, f"duplicate_id:{rec_id}"))
            continue
        seen_ids.add(rec_id)

        prefix = base_sig.split()[0]
        district = imp.clean_opt(row["Härad"])
        country = imp_v.infer_viking_country(prefix, district)
        period, year_from, year_to, basis = parse_dating(per)
        sections = parse_medieval_sections(per, tx)

        rune_types_raw = imp.clean_opt(row["Runtyper"])
        rune_variant = parse_medieval_rune_variants(rune_types_raw or "")
        if rune_variant:
            for v in rune_variant:
                variant_counts[v] += 1
        else:
            variant_counts["unnamed"] += 1

        fn_body = fn_map.get(sig, "").strip()
        fv_body = fv_map.get(sig, "").strip()
        en_body = en_map.get(sig, "").strip()

        readings: list[dict[str, Any]] = []
        if fn_body and fn_body != "°":
            readings.append(
                {
                    "kind": "fornspr",
                    "language_label": "Old Swedish / Old Danish / Old Norse",
                    "text": fn_body,
                    "source": {"database": cfg["database"], "file": "FORNSPR", "signum": sig},
                }
            )
        if fv_body and fv_body != "°":
            readings.append(
                {
                    "kind": "fvn",
                    "language_label": "Old West Norse (FVN)",
                    "text": fv_body,
                    "source": {"database": cfg["database"], "file": "FVN", "signum": sig},
                }
            )
        if en_body and en_body != "°":
            readings.append(
                {
                    "kind": "english",
                    "language_label": "English translation (Rundata)",
                    "text": en_body,
                    "source": {"database": cfg["database"], "file": "ENGLISH", "signum": sig},
                }
            )

        language = classify_language(ovrigt, tx, fv_body, en_body)
        lang_counts[language] += 1
        period_counts[period] += 1
        prefix_counts[prefix] += 1

        tokens = tokenise_medieval(tx, fv_body if fv_body and fv_body != "°" else "", language)
        total_tokens += len(tokens)
        latin_script_tokens += sum(1 for t in tokens if t["unlinked_reason"] == "latin_script")
        latin_text_tokens += sum(1 for t in tokens if t["unlinked_reason"] == "latin_text")
        futhark_tokens += sum(1 for t in tokens if t["unlinked_reason"] == "futhark_row")

        obj_type = imp.clean_opt(row["Föremål"])
        mat_type = imp.clean_opt(row["Materialtyp"])
        mat = imp.clean_opt(row["Material"])

        def lookup_en(cat: str, val: str | None) -> str | None:
            if val is None:
                return None
            en_val = vocab.get((cat, val))
            if en_val is None:
                untranslated[(cat, val)] += 1
            return en_val

        record = {
            "format_version": 1,
            "id": rec_id,
            "signum": base_sig,
            "rundata_signum": sig,
            "other_signa": imp.extract_other_signa(
                str(row.get("Alternativt signum", "")),
                str(row.get("Referens", "")),
                sig,
            ),
            "language": language,
            "object": {
                "type": obj_type,
                "object_type_sv": obj_type,
                "object_type_en": lookup_en("object_type", obj_type),
                "material_type": mat_type,
                "material_type_sv": mat_type,
                "material_type_en": lookup_en("material_type", mat_type),
                "material": mat,
                "material_sv": mat,
                "material_en": lookup_en("material", mat),
                "find_place": {
                    "place": imp.clean_opt(row["Plats"]),
                    "parish": imp.clean_opt(row["Socken"]),
                    "district": district,
                    "municipality": imp.clean_opt(row["Kommun"]),
                    "country": country,
                },
                "current_location": imp.clean_opt(row["Placering"]),
                "lost": lost,
            },
            "dating": {
                "text": per,
                "period": period,
                "year_from": year_from,
                "year_to": year_to,
                "basis": basis,
            },
            "inscription": {
                "transliteration": tx,
                "ornamental": False,
                "rune_variant": rune_variant,
                "rune_types_raw": rune_types_raw,
                "style": imp.clean_opt(row["Stilgruppering"]),
                "sections": sections,
            },
            "readings": readings,
            "tokens": tokens,
            "source": {
                "database": cfg["database"],
                "version": cfg["version"],
                "archive": cfg["archive"],
                "sha256": cfg["sha256"],
                "downloaded": cfg["downloaded"],
                "url": cfg["official_url"],
                "licence": cfg["licence"],
            },
        }
        (out_dir / f"{rec_id}.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        written += 1

    # Write report.
    omit_by_reason = collections.Counter(r.split(":")[0] for _, _, r in omitted)
    lines = [
        "# Medieval Inscriptions Import Report",
        "",
        f"- Source archive: `{cfg['archive']}` (SHA-256 `{cfg['sha256']}`)",
        f"- Imported records (`{cfg['inscriptions_dir']}/`): **{written}**",
        f"- Total tokens: **{total_tokens}**",
        f"- Latin-capital (`{{ }}`) tokens (`latin_script`): **{latin_script_tokens}**",
        f"- Latin text tokens (`latin_text`): **{latin_text_tokens}**",
        f"- Futhark/alphabet row tokens (`futhark_row`): **{futhark_tokens}**",
        "",
        "## Period breakdown",
        "",
        "| Period | Count |",
        "| --- | ---: |",
    ]
    for k, v in period_counts.most_common():
        lines.append(f"| `{k}` | {v} |")
    lines.extend(["", "## Language classification", "", "| Language | Count |", "| --- | ---: |"])
    for k, v in lang_counts.most_common():
        lines.append(f"| `{k}` | {v} |")
    lines.extend(["", "## Rune variant (only where named in Runtyper)", "", "| Variant | Count |", "| --- | ---: |"])
    for k, v in variant_counts.most_common():
        lines.append(f"| `{k}` | {v} |")
    lines.extend(["", "## Top signature groups", "", "| Prefix | Count |", "| --- | ---: |"])
    for k, v in prefix_counts.most_common(15):
        lines.append(f"| `{k}` | {v} |")
    lines.extend(["", "## Excluded records summary", "", "| Reason | Count |", "| --- | ---: |"])
    for k, v in omit_by_reason.most_common():
        lines.append(f"| `{k}` | {v} |")
    non_gotland_omitted = [(s, p, r) for s, p, r in omitted if r != "gotland_medieval_corpus"]
    lines.extend(["", f"## Non-Gotland excluded records ({len(non_gotland_omitted)})", "", "| Signum | Dating | Reason |", "| --- | --- | --- |"])
    for s, p, r in non_gotland_omitted:
        lines.append(f"| `{s}` | `{p}` | `{r}` |")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "written": written,
        "total_tokens": total_tokens,
        "latin_script_tokens": latin_script_tokens,
        "latin_text_tokens": latin_text_tokens,
        "futhark_tokens": futhark_tokens,
        "periods": dict(period_counts),
        "languages": dict(lang_counts),
        "omitted_by_reason": dict(omit_by_reason),
        "untranslated_unique": len(untranslated),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
