#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Import Proto-Norse inscriptions from official Rundata 3.1 (srd2014.zip).

Selects records whose Period/Datering names the Proto-Norse period (U / urnord).
Keeps Rundata text verbatim. Purely ornamental records (°) are reported in
reports/import.md and not written as inscription files.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import re
import sys
import zipfile
from typing import Any

import normalise as norm

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOCAB_PATH = ROOT / "data" / "vocabulary-sv-en.tsv"
VOCAB_CATEGORIES = ("object_type", "material_type", "material")

SEC_RE = re.compile(r"§([A-Z]+)")
SEP_ONLY = set("·:×¤'+÷¶")
PERIOD_U_RE = re.compile(r"(?:^|\b)U(?:\b|/|$)")
BASIS_RE = re.compile(r"\(([A-ZÅÄÖØÆ][^)]*)\)")

SWEDISH_PREFIXES = {
    "Bo", "D", "Ds", "G", "Gs", "Hr", "Hs", "J", "Lp", "M", "Nä", "SE",
    "Sm", "Sö", "U", "Vg", "Vr", "Vs", "Ån", "Ög", "Öl",
}


def slugify_signum(base_signum: str) -> str:
    """Create a stable ASCII lowercase slug from a base Rundata signum."""
    s = base_signum.lower()
    s = (
        s.replace("ö", "o")
        .replace("ä", "a")
        .replace("å", "a")
        .replace("ø", "o")
        .replace("æ", "ae")
        .replace("ð", "d")
        .replace("þ", "th")
    )
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def split_signum_and_flags(rundata_signum: str) -> tuple[str, bool]:
    """Return `(display_signum, lost_flag)` from a Rundata signum with trailing flags."""
    lost = "†" in rundata_signum
    parts = rundata_signum.strip().split()
    if len(parts) >= 2:
        return " ".join(parts[:2]), lost
    return rundata_signum.strip(), lost


def infer_country(prefix: str, district: str | None) -> str | None:
    """Infer modern country code from Rundata signum prefix and district."""
    if prefix == "N":
        return "NO"
    if prefix in SWEDISH_PREFIXES:
        return "SE"
    if prefix == "DR":
        if not district:
            return None
        d = district.lower()
        if any(r in d for r in ("skåne", "blekinge", "halland")):
            return "SE"
        if "sydslesvig" in d:
            return "DE"
        if any(
            r in d
            for r in (
                "fyn", "nørrejylland", "sønderjylland", "sjælland",
                "bornholm", "lolland", "falster", "langeland", "jylland",
            )
        ):
            return "DK"
        if district.strip() == "?":
            return None
        return "DK"
    return None


def extract_dating_basis(text: str) -> str | None:
    """Extract parenthetical scholarly citations starting with an uppercase letter."""
    matches = [m.strip() for m in BASIS_RE.findall(text) if m.strip()]
    if not matches:
        return None
    # Deduplicate while preserving order.
    deduped: list[str] = []
    for item in matches:
        if item not in deduped:
            deduped.append(item)
    return "; ".join(deduped)


def parse_dating(text: str) -> tuple[str, int | None, int | None, str | None]:
    """Classify period tag, extract numeric year bounds conservatively, and extract basis."""
    low = text.lower()
    if "§a=u" in low or "u/v" in low:
        period = "proto_norse_and_viking"
    elif "u?" in low or "sentida?" in low or "osäker" in low:
        period = "proto_norse_uncertain"
    else:
        period = "proto_norse"

    basis = extract_dating_basis(text)

    # Strip parenthetical citations and comma-separated cross-references before
    # parsing numbers so reference years (Imer 2007, Fv 2011) and signa (G 204)
    # are never misread as dating years.
    cleaned = re.sub(r"\([^)]*\)", "", text)
    cleaned = cleaned.split(",")[0].strip()

    # Exact single "U ca 160".
    m_single_ca = re.fullmatch(r"U\s+ca\s+(\d{3,4})", cleaned)
    if m_single_ca:
        y = int(m_single_ca.group(1))
        return period, y, y, basis

    # Century range such as "s 400-t - b 500-t" or "400-500-t".
    m_cent_pair = re.search(r"\b(\d)00-t\s*[-–]\s*(?:[bsm]\s*)?(\d)00-t\b", cleaned)
    if m_cent_pair:
        return period, int(m_cent_pair.group(1)) * 100, int(m_cent_pair.group(2)) * 100 + 99, basis

    m_cent_short = re.search(r"\b(\d)00\s*[-–]\s*(\d)00-t\b", cleaned)
    if m_cent_short:
        return period, int(m_cent_short.group(1)) * 100, int(m_cent_short.group(2)) * 100 + 99, basis

    # Explicit year ranges such as "375/400-460/470", "ca 200-400", "ca 650 - ca 700".
    m_range = re.search(
        r"(\d{3,4})(?:/\d{3,4})?\s*[-–]\s*(?:ca\s*)?(?:\d{3,4}/)?(\d{3,4})",
        cleaned,
    )
    if m_range:
        return period, int(m_range.group(1)), int(m_range.group(2)), basis

    # Single century such as "500-t" (skip qualified "ej äldre än m 500-t" without upper bound).
    if "ej äldre än" not in low:
        m_century = re.search(r"\b(\d)00-t\b", cleaned)
        if m_century:
            c = int(m_century.group(1)) * 100
            return period, c, c + 99, basis

    m_ca = re.search(r"\bca\s+(\d{3,4})\b", cleaned)
    if m_ca:
        y = int(m_ca.group(1))
        return period, y, y, basis

    return period, None, None, basis


def extract_other_signa(alt_sig: str, referens: str, rundata_signum: str) -> list[str]:
    """Extract alternate signa listed in RUNDATA.xls without duplicating primary signum."""
    out: list[str] = []
    seen = {rundata_signum.strip().lower()}
    base, _ = split_signum_and_flags(rundata_signum)
    seen.add(base.lower())

    def add(val: str) -> None:
        v = val.strip().rstrip(".,;")
        if v and v.lower() not in seen:
            seen.add(v.lower())
            out.append(v)

    if alt_sig.strip():
        for part in re.split(r"[;,]", alt_sig):
            p = part.strip()
            if p:
                add(p)

    if referens.strip():
        for m in re.finditer(r"\bKJ\s*\d+[A-Za-z]?\b", referens):
            add(re.sub(r"\s+", " ", m.group(0)))
        for m in re.finditer(r"\bDK\s+nr\.?:\s*([A-Za-zÆØÅæøå]+\s+\d+[A-Za-z]?)", referens):
            add("DK " + re.sub(r"\s+", " ", m.group(1)))

    return out


def parse_sections(dating_text: str, tx: str) -> list[dict[str, Any]]:
    """Split Rundata transliteration into sections (§...) and lines (¶)."""
    matches = list(SEC_RE.finditer(tx))
    if not matches:
        raw_sections = [("A", None, tx)]
    else:
        raw_sections = []
        for idx, m in enumerate(matches):
            label = m.group(0)
            code = m.group(1)
            start = m.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(tx)
            body = tx[start:end].strip()
            variant_group = None
            if code in ("P", "Q", "R") or (len(code) == 2 and code[0] in ("P", "Q", "R")):
                variant_group = code[0]
            raw_sections.append((label, variant_group, body))

    explicit_periods: dict[str, str] = {}
    for m in re.finditer(r"(§[A-Z]+)\s*=\s*([UVM])\b", dating_text):
        sec_lbl, per_code = m.group(1), m.group(2)
        explicit_periods[sec_lbl] = (
            "proto_norse" if per_code == "U" else "viking" if per_code == "V" else "other"
        )

    sections: list[dict[str, Any]] = []
    for label, vgroup, body in raw_sections:
        period = explicit_periods.get(label, "proto_norse")
        line_parts = [lp.strip() for lp in body.split("¶")] if body else [""]
        lines = [
            {
                "index": li,
                "text": lt,
                "runes": None,
                "letter_ids": None,
                "direction": None,
                "damage": None,
            }
            for li, lt in enumerate(line_parts)
        ]
        sections.append(
            {
                "label": label,
                "variant_group": vgroup,
                "period": period,
                "lines": lines,
            }
        )
    return sections


def tokenise_inscription(tx: str, sections: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Tokenise only Proto-Norse sections with exact UTF-8 byte spans."""
    tx_bytes = tx.encode("utf-8")
    tokens: list[dict[str, Any]] = []
    sec_matches = list(SEC_RE.finditer(tx))

    if not sec_matches:
        sec_ranges = [("A", 0, len(tx))]
    else:
        sec_ranges = []
        for idx, m in enumerate(sec_matches):
            end = sec_matches[idx + 1].start() if idx + 1 < len(sec_matches) else len(tx)
            sec_ranges.append((m.group(0), m.end(), end))

    period_by_label = {s["label"]: s["period"] for s in sections}

    for label, char_start, char_end in sec_ranges:
        if period_by_label.get(label) != "proto_norse":
            continue
        byte_base = len(tx[:char_start].encode("utf-8"))
        slice_text = tx[char_start:char_end]
        for m in re.finditer(r"\S+", slice_text):
            raw = m.group(0)
            if all(ch in SEP_ONLY or ch in norm.MARKUP_STRIP or ch in "°¬" for ch in raw) or raw == "...":
                continue
            start_b = byte_base + len(slice_text[: m.start()].encode("utf-8"))
            end_b = start_b + len(raw.encode("utf-8"))
            if tx_bytes[start_b:end_b].decode("utf-8") != raw:
                raise ValueError(f"byte span mismatch for {raw!r} in {tx!r}")
            p_norm, _variants, reason = norm.normalise_token(raw)
            tokens.append(
                {
                    "index": len(tokens),
                    "section": label,
                    "raw": raw,
                    "span": {"start": start_b, "end": end_b},
                    "normalised": p_norm,
                    "links": [],
                    "unlinked_reason": reason or "unmatched_pending",
                }
            )
    return tokens


def clean_opt(val: Any) -> str | None:
    s = str(val).strip()
    return s if s else None


def load_vocabulary(vocab_path: pathlib.Path = VOCAB_PATH) -> dict[tuple[str, str], str]:
    """Load the reviewed Swedish-to-English vocabulary TSV keyed by `(category, sv)`."""
    vocab: dict[tuple[str, str], str] = {}
    saw_header = False
    for lineno, raw_line in enumerate(vocab_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip("\n\r")
        if not line or line.startswith("#"):
            continue
        if not saw_header:
            if line != "category\tsv\ten":
                raise ValueError(
                    f"{vocab_path}:{lineno}: expected header 'category\\tsv\\ten', got {line!r}"
                )
            saw_header = True
            continue
        parts = line.split("\t")
        if len(parts) != 3:
            raise ValueError(f"{vocab_path}:{lineno}: expected 3 tab-separated columns, got {len(parts)}")
        category, sv, en = parts
        if category not in VOCAB_CATEGORIES:
            raise ValueError(f"{vocab_path}:{lineno}: invalid category {category!r}")
        if not sv or not en or sv != sv.strip() or en != en.strip():
            raise ValueError(f"{vocab_path}:{lineno}: empty or padded term {parts!r}")
        key = (category, sv)
        if key in vocab:
            raise ValueError(f"{vocab_path}:{lineno}: duplicate vocabulary entry {key!r}")
        vocab[key] = en
    if not saw_header:
        raise ValueError(f"{vocab_path}: missing header row")
    return vocab


def translate_vocab(
    vocab: dict[tuple[str, str], str],
    category: str,
    value: str | None,
) -> str | None:
    """Translate a Swedish object or material value using `vocab`; raise if missing."""
    if value is None:
        return None
    key = (category, value)
    if key not in vocab:
        raise KeyError(f"missing vocabulary translation for category={category!r} sv={value!r}")
    return vocab[key]


def build_object_fields(
    vocab: dict[tuple[str, str], str],
    obj_type: str | None,
    mat_type: str | None,
    material: str | None,
) -> dict[str, str | None]:
    """Return verbatim and bilingual object/material metadata fields."""
    return {
        "type": obj_type,
        "object_type_sv": obj_type,
        "object_type_en": translate_vocab(vocab, "object_type", obj_type),
        "material_type": mat_type,
        "material_type_sv": mat_type,
        "material_type_en": translate_vocab(vocab, "material_type", mat_type),
        "material": material,
        "material_sv": material,
        "material_en": translate_vocab(vocab, "material", material),
    }


def apply_vocabulary_to_corpus(root: pathlib.Path = ROOT) -> int:
    """Update only object/material `*_sv` and `*_en` fields in place without touching links."""
    vocab = load_vocabulary(root / "data" / "vocabulary-sv-en.tsv")
    inscriptions_dir = root / "inscriptions"
    count = 0
    for path in sorted(inscriptions_dir.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        obj = record["object"]
        bilingual = build_object_fields(
            vocab,
            obj["type"],
            obj["material_type"],
            obj["material"],
        )
        new_obj = {
            **bilingual,
            "find_place": obj["find_place"],
            "current_location": obj["current_location"],
            "lost": obj["lost"],
        }
        record["object"] = new_obj
        path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        count += 1
    return count


def strip_signum_prefix(line: str, signum: str) -> str:
    if not line.startswith(signum):
        raise ValueError(f"line {line!r} does not start with signum {signum!r}")
    return line[len(signum):].strip()


def build_readings(
    sig: str,
    fn_line: str,
    fv_line: str,
    en_line: str,
    source_version: str,
) -> list[dict[str, Any]]:
    readings: list[dict[str, Any]] = []
    specs = [
        ("fornspr", "urnordisk", "FORNSPR", fn_line),
        ("fvn", "urnordisk", "FVN", fv_line),
        ("english", "en", "ENGLISH", en_line),
    ]
    for kind, lang_label, file_name, line in specs:
        text = strip_signum_prefix(line, sig)
        if not text:
            continue
        readings.append(
            {
                "kind": kind,
                "language_label": lang_label,
                "text": text,
                "scholar": None,
                "source": {
                    "database": source_version,
                    "file": file_name,
                    "signum": sig,
                },
            }
        )
    return readings


def format_import_report(
    source_cfg: dict[str, Any],
    total_rows: int,
    selected_count: int,
    mapped_count: int,
    token_counts: dict[str, int],
    unmapped: list[tuple[str, str, str]],
    mixed: list[tuple[str, str, list[tuple[str, str]]]],
    anomalies: list[str],
) -> str:
    lines = [
        "# Rundata Proto-Norse Import Report",
        "",
        "Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),",
        f"<{source_cfg['official_url']}>.",
        "",
        "## Source",
        "",
        f"- Database: {source_cfg['database']}",
        f"- Version: {source_cfg['version']} (updated {source_cfg['updated']})",
        f"- Archive: `{source_cfg['archive']}`",
        f"- SHA-256: `{source_cfg['sha256']}`",
        f"- Downloaded: {source_cfg['downloaded']}",
        f"- Licence: `{source_cfg['licence']}`",
        "",
        "## Selection rule",
        "",
        "Records are selected from `RUNDATA.xls` where the `Period/Datering` column",
        "matches either:",
        "",
        "- `re.search(r'(?:^|\\b)U(?:\\b|/|$)', period)` (Proto-Norse `U`, `U/V`, `§A=U`, `U?`), or",
        "- `'urnord' in period.lower()` (explicit Swedish label *urnordisk*).",
        "",
        "Mixed-period records (such as `Sö 32 $U/V`) are imported with all sections",
        "preserved verbatim; only sections with `period: \"proto_norse\"` are tokenised.",
        "",
        "## Counts",
        "",
        f"- Total rows in `RUNDATA.xls`: {total_rows}",
        f"- Selected Proto-Norse records: {selected_count}",
        f"- Mapped inscription files written: {mapped_count}",
        f"- Unmapped records: {len(unmapped)}",
        f"- Total tokens in Proto-Norse sections: {sum(token_counts.values())}",
    ]
    for reason in sorted(token_counts):
        lines.append(f"  - `{reason}`: {token_counts[reason]}")

    lines.extend(["", "## Unmapped records", ""])
    if unmapped:
        lines.extend(
            [
                "| Rundata signum | Period/Datering | Reason |",
                "| --- | --- | --- |",
            ]
        )
        for sig, per, reason in unmapped:
            lines.append(f"| `{sig}` | {per} | `{reason}` |")
    else:
        lines.append("None.")

    lines.extend(["", "## Mixed-period records", ""])
    if mixed:
        lines.extend(
            [
                "| Rundata signum | Period/Datering | Sections |",
                "| --- | --- | --- |",
            ]
        )
        for sig, per, secs in mixed:
            sec_str = ", ".join(f"`{lbl}`={p}" for lbl, p in secs)
            lines.append(f"| `{sig}` | {per} | {sec_str} |")
    else:
        lines.append("None.")

    lines.extend(["", "## Upstream anomalies preserved verbatim", ""])
    if anomalies:
        for item in anomalies:
            lines.append(f"- {item}")
    else:
        lines.append("None.")

    lines.append("")
    return "\n".join(lines)


def import_archive(zip_path: pathlib.Path, root: pathlib.Path = ROOT) -> dict[str, Any]:
    source_cfg = json.loads((root / "config" / "source.json").read_text(encoding="utf-8"))
    vocab = load_vocabulary(root / "data" / "vocabulary-sv-en.tsv")
    raw = zip_path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    expected_sha = source_cfg["sha256"]
    if actual_sha != expected_sha:
        raise ValueError(
            f"archive SHA-256 mismatch: got {actual_sha}, expected {expected_sha}"
        )

    source_block = {
        "database": source_cfg["database"],
        "version": source_cfg["version"],
        "archive": source_cfg["archive"],
        "sha256": source_cfg["sha256"],
        "downloaded": source_cfg["downloaded"],
        "url": source_cfg["official_url"],
        "licence": source_cfg["licence"],
    }

    import xlrd  # lazy import so helper unit tests run without xlrd

    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        wb = xlrd.open_workbook(file_contents=zf.read("RUNDATA.xls"))
        sh = wb.sheet_by_index(0)
        headers = [sh.cell_value(0, c) for c in range(sh.ncols)]

        def load_txt(name: str) -> list[str]:
            return [
                line
                for line in zf.read(name).decode("utf-8-sig").splitlines()
                if line.strip() and not line.startswith("!")
            ]

        rt = load_txt("RUNTEXT")
        fn = load_txt("FORNSPR")
        fv = load_txt("FVN")
        en = load_txt("ENGLISH")
        if not (len(rt) == len(fn) == len(fv) == len(en) == sh.nrows - 1):
            raise ValueError("row count mismatch between RUNDATA.xls and text files")

    out_dir = root / "inscriptions"
    out_dir.mkdir(parents=True, exist_ok=True)
    for existing in out_dir.glob("*.json"):
        existing.unlink()

    unmapped: list[tuple[str, str, str]] = []
    mixed: list[tuple[str, str, list[tuple[str, str]]]] = []
    anomalies: list[str] = []
    token_counts: dict[str, int] = {}
    seen_ids: set[str] = set()
    mapped = 0
    selected = 0

    for i in range(1, sh.nrows):
        row = dict(zip(headers, [sh.cell_value(i, c) for c in range(sh.ncols)]))
        sig = str(row["Signum"]).strip()
        per = str(row["Period/Datering"]).strip()
        if not (PERIOD_U_RE.search(per) or "urnord" in per.lower()):
            continue
        selected += 1

        tx = strip_signum_prefix(rt[i - 1], sig)
        if tx == "°" or not tx:
            unmapped.append(
                (sig, per, "ornamental_only" if tx == "°" else "empty_transliteration")
            )
            continue

        base_sig, lost = split_signum_and_flags(sig)
        rec_id = slugify_signum(base_sig)
        if rec_id in seen_ids:
            raise ValueError(f"duplicate inscription id {rec_id!r} from {sig!r}")
        seen_ids.add(rec_id)

        if tx.count("[") != tx.count("]") or tx.count("{") != tx.count("}"):
            anomalies.append(f"`{sig}`: unbalanced brackets in transliteration `{tx}`")

        prefix = base_sig.split()[0]
        district = clean_opt(row["Härad"])
        country = infer_country(prefix, district)
        period, year_from, year_to, basis = parse_dating(per)
        sections = parse_sections(per, tx)
        if any(s["period"] != "proto_norse" for s in sections):
            mixed.append((sig, per, [(s["label"], s["period"]) for s in sections]))
        tokens = tokenise_inscription(tx, sections)
        for tok in tokens:
            reason = tok["unlinked_reason"] or "linked"
            token_counts[reason] = token_counts.get(reason, 0) + 1

        record = {
            "format_version": 1,
            "id": rec_id,
            "signum": base_sig,
            "rundata_signum": sig,
            "other_signa": extract_other_signa(
                str(row["Alternativt signum"]),
                str(row["Referens"]),
                sig,
            ),
            "object": {
                **build_object_fields(
                    vocab,
                    clean_opt(row["Föremål"]),
                    clean_opt(row["Materialtyp"]),
                    clean_opt(row["Material"]),
                ),
                "find_place": {
                    "place": clean_opt(row["Plats"]),
                    "parish": clean_opt(row["Socken"]),
                    "district": district,
                    "municipality": clean_opt(row["Kommun"]),
                    "country": country,
                },
                "current_location": clean_opt(row["Placering"]),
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
                "sections": sections,
            },
            "readings": build_readings(sig, fn[i - 1], fv[i - 1], en[i - 1], source_cfg["version"]),
            "tokens": tokens,
            "source": source_block,
        }

        out_path = out_dir / f"{rec_id}.json"
        out_path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        mapped += 1

    report_dir = root / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    report_md = format_import_report(
        source_cfg=source_cfg,
        total_rows=sh.nrows - 1,
        selected_count=selected,
        mapped_count=mapped,
        token_counts=token_counts,
        unmapped=unmapped,
        mixed=mixed,
        anomalies=anomalies,
    )
    (report_dir / "import.md").write_text(report_md, encoding="utf-8")

    return {
        "total_rows": sh.nrows - 1,
        "selected": selected,
        "mapped": mapped,
        "unmapped": len(unmapped),
        "tokens": sum(token_counts.values()),
        "token_counts": token_counts,
        "mixed": len(mixed),
        "anomalies": len(anomalies),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=pathlib.Path, help="Path to srd2014.zip")
    parser.add_argument("--root", type=pathlib.Path, default=ROOT, help="Repository root")
    parser.add_argument(
        "--apply-vocabulary",
        action="store_true",
        help="Add *_sv and *_en object/material fields in place without modifying tokens or links",
    )
    args = parser.parse_args(argv)
    if args.apply_vocabulary:
        updated = apply_vocabulary_to_corpus(args.root)
        print(json.dumps({"updated": updated}, indent=2, sort_keys=True))
        return 0
    if args.archive is None:
        parser.error("archive path is required unless --apply-vocabulary is passed")
    summary = import_archive(args.archive, args.root)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
