#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Import Viking Age inscriptions from official Rundata 3.1 (srd2014.zip).

Selects records whose Period/Datering names the Viking Age (V), including mixed
records (U/V, V/M), keeping Rundata text, signs, sections, and variant readings
(§P, §Q) verbatim. Does NOT touch the 278 Proto-Norse records in inscriptions/.

Rune variant is populated ONLY where Rundata's Runtyper column explicitly names
it (kortkvist, långkvist, stavlösa). It is never inferred from region, date, or
transliteration appearance.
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

ROOT = pathlib.Path(__file__).resolve().parent.parent

PERIOD_V_RE = re.compile(r"(?:^|\b)V(?:\b|/|$)")
SEC_RE = re.compile(r"§([A-Z]+)")
SEP_ONLY = set("·:×¤'+÷¶")
WORD_SPLIT_RE = re.compile(r"[\s·:×¤'+÷¶|]+")

# Country mapping directly from bskr_rdm.pdf pp. 1-2.
PREFIX_COUNTRY: dict[str, str | None] = {
    "Bo": "SE", "D": "SE", "Ds": "SE", "G": "SE", "Gs": "SE", "Hr": "SE",
    "Hs": "SE", "J": "SE", "Lp": "SE", "M": "SE", "Nä": "SE", "SE": "SE",
    "Sm": "SE", "Sö": "SE", "U": "SE", "Vg": "SE", "Vr": "SE", "Vs": "SE",
    "Ån": "SE", "Ög": "SE", "Öl": "SE",
    "N": "NO",
    "DE": "DE",
    "E": "GB", "Sc": "GB", "Sh": "GB", "Or": "GB",
    "F": "FR",
    "FI": "FI",
    "FR": "FO",
    "GR": "GL",
    "IM": "IM",
    "IR": "IE",
    "IS": "IS",
    "IT": "IT",
    "LV": "LV",
    "NL": "NL",
    "PL": "PL",
    "RU": "RU",
    "UA": "UA",
    "By": "TR",
}


def infer_viking_country(prefix: str, district: str | None) -> str | None:
    if prefix == "DR":
        return imp.infer_country(prefix, district)
    return PREFIX_COUNTRY.get(prefix)


def parse_rune_variants(runtyper: str) -> list[str] | None:
    """Extract Younger Futhark variants ONLY when explicitly named in Runtyper."""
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
    return variants if variants else None


def _century_bounds(century: int, qual: str | None) -> tuple[int, int]:
    """Return conservative numeric bounds for a Swedish century expression.

    Rundata `bskr_rdm.pdf` does not define exact numeric cutoffs for `b` (början),
    `m` (mitten), and `s` (slutet), so we split a century into thirds:
    early = 00-33, mid = 34-66, late = 67-99; halves are 00-49 and 50-99.
    """
    q = (qual or "").strip().lower()
    if q in ("b", "början av", "första delen av"):
        return century, century + 33
    if q in ("m", "mitten av"):
        return century + 34, century + 66
def _century_bounds(year: int, qual: str | None) -> tuple[int, int]:
    """Convert a century or decade base year + qualifier into (year_from, year_to).

    Rundata abbreviations (bskr_rdm.pdf / dating conventions):
    - b = början (beginning third), m = mitten (middle third), s = slutet (end third)
    - första/andra/senare hälften = first/second half
    - Non-multiples of 100 (e.g. 1030-t, 1280-t) are decades (1030-1039), not centuries.
    """
    q = (qual or "").strip().lower()
    if year % 100 != 0:
        if q in ("b", "början av", "första delen av"):
            return year, year + 3
        if q in ("m", "mitten av"):
            return year + 4, year + 6
        if q in ("s", "slutet av", "senare delen av"):
            return year + 7, year + 9
        if q == "första hälften av":
            return year, year + 4
        if q in ("andra hälften av", "senare hälften av"):
            return year + 5, year + 9
        return year, year + 9
    if q in ("b", "början av", "första delen av"):
        return year, year + 33
    if q in ("m", "mitten av"):
        return year + 34, year + 66
    if q in ("s", "slutet av", "senare delen av"):
        return year + 67, year + 99
    if q == "första hälften av":
        return year, year + 49
    if q in ("andra hälften av", "senare hälften av"):
        return year + 50, year + 99
    return year, year + 99


_CENT_QUAL = (
    r"(?:(?i:första hälften av|andra hälften av|senare hälften av|"
    r"första delen av|senare delen av|början av|mitten av|slutet av)|[bsm])"
)


def parse_viking_dating(text: str) -> tuple[str, int | None, int | None, str | None]:
    low = text.lower()
    has_u = bool(re.search(r"\bU\b", text))
    has_m = bool(re.search(r"\bM\b", text))
    if has_u:
        period = "proto_norse_and_viking"
    elif has_m:
        period = "viking_and_medieval"
    elif "v?" in low or "osäker" in low:
        period = "viking_uncertain"
    else:
        period = "viking"

    basis = imp.extract_dating_basis(text)
    cleaned = re.sub(r"\([^)]*\)", "", text)
    cleaned = cleaned.split(",")[0].strip()
    # Normalise spelled-out "-talet" to "-t" for uniform century matching.
    cleaned_norm = re.sub(r"(\d{3,4})-talet\b", r"\1-t", cleaned)

    year_from: int | None = None
    year_to: int | None = None

    # 1. Century-to-century range with optional qualifiers (e.g. "s 1100-t - b 1200-t").
    # Keep [bsm] matching case-sensitive so period marker "M" never matches "m" (mitten).
    m_cent_range = re.search(
        rf"(?:({_CENT_QUAL})\s+)?(\d{{3,4}})-t\??\s*[-–]\s*(?:({_CENT_QUAL})\s+)?(\d{{3,4}})-t\??",
        cleaned_norm,
    )
    # 2. Century-to-year range (e.g. "s 1200-t - omkr. 1300", "senare delen av 900-t - omkr. 1000").
    m_cent_to_yr = re.search(
        rf"(?:({_CENT_QUAL})\s+)?(\d{{3,4}})-t\??\s*[-–]\s*(?:(?i:ca|omkr\.?)\s+)?(\d{{3,4}})\b",
        cleaned_norm,
    )
    # 3. Year-to-century range (e.g. "ca 1150 - b 1200-t").
    m_yr_to_cent = re.search(
        rf"(?:(?i:ca|omkr\.?)\s+)?(\d{{3,4}})\s*[-–]\s*(?:({_CENT_QUAL})\s+)?(\d{{3,4}})-t\??",
        cleaned_norm,
    )
    # 4. Short century range (e.g. "900-1000-t").
    m_cent_short = re.search(r"\b(\d)00\s*[-–]\s*(\d)00-t\b", cleaned_norm)
    # 5. Explicit year ranges (e.g. "675-775/800", "ca 1250-1300").
    m_yr_range = re.search(
        r"(\d{3,4})(?:/\d{3,4})?\s*[-–]\s*(?:(?i:ca|omkr\.?)\s*)?(?:\d{3,4}/)?(\d{3,4})",
        cleaned_norm,
    )
    # 6. Single century or decade with optional qualifier (e.g. "andra hälften av 1200-t", "s 1200-t", "M 1300-t", "V 1030-t").
    m_cent = re.search(
        rf"(?:({_CENT_QUAL})\s+)?\b(\d{{3,4}})-t\b",
        cleaned_norm,
    )
    # 7. Approximate single year ("ca 1200", "omkr. 1000").
    m_ca_yr = re.search(r"\b(?:ca|omkr\.?)\s*(\d{3,4})\b", cleaned_norm, re.IGNORECASE)

    # Skip unqualified single bound when preceded by open-ended "ej yngre än" / "ej äldre än" / "före" / "efter".
    open_ended = any(
        kw in cleaned_norm.lower()
        for kw in ("ej yngre än", "ej äldre än", "före ", "efter ")
    )

    if m_cent_range:
        y1, _ = _century_bounds(int(m_cent_range.group(2)), m_cent_range.group(1))
        _, y2 = _century_bounds(int(m_cent_range.group(4)), m_cent_range.group(3))
        if 300 <= y1 <= 1600 and 300 <= y2 <= 1600:
            year_from, year_to = y1, y2
    elif m_cent_to_yr:
        y1, _ = _century_bounds(int(m_cent_to_yr.group(2)), m_cent_to_yr.group(1))
        y2 = int(m_cent_to_yr.group(3))
        if 300 <= y1 <= 1600 and 300 <= y2 <= 1600:
            year_from, year_to = y1, y2
    elif m_yr_to_cent:
        y1 = int(m_yr_to_cent.group(1))
        _, y2 = _century_bounds(int(m_yr_to_cent.group(3)), m_yr_to_cent.group(2))
        if 300 <= y1 <= 1600 and 300 <= y2 <= 1600:
            year_from, year_to = y1, y2
    elif m_cent_short:
        year_from = int(m_cent_short.group(1)) * 100
        year_to = int(m_cent_short.group(2)) * 100 + 99
    elif m_yr_range:
        y1, y2 = int(m_yr_range.group(1)), int(m_yr_range.group(2))
        if 300 <= y1 <= 1600 and 300 <= y2 <= 1600:
            year_from, year_to = y1, y2
    elif m_cent and not open_ended:
        c = int(m_cent.group(2))
        if 500 <= c <= 1500:
            year_from, year_to = _century_bounds(c, m_cent.group(1))
    elif m_ca_yr and not open_ended:
        y = int(m_ca_yr.group(1))
        if 300 <= y <= 1600:
            year_from, year_to = y, y

    return period, year_from, year_to, basis


def section_periods_from_dating(dating_text: str) -> dict[str, str]:
    """Parse explicit per-section period assignments such as '§A=U ..., §B=V'."""
    out: dict[str, str] = {}
    for m in re.finditer(r"(§[A-Z]+)\s*=\s*([UVM])(?:\b|/|\?)", dating_text):
        lbl, code = m.group(1), m.group(2)
        if code == "U":
            out[lbl] = "proto_norse"
        elif code == "V":
            out[lbl] = "viking"
        elif code == "M":
            out[lbl] = "medieval"
    return out


def parse_viking_sections(dating_text: str, translit: str) -> list[dict[str, Any]]:
    explicit = section_periods_from_dating(dating_text)
    matches = list(SEC_RE.finditer(translit))
    if not matches:
        default_period = "viking"
        if re.search(r"\bU\b", dating_text) and not re.search(r"\bV\b", dating_text):
            default_period = "proto_norse"
        elif re.search(r"\bM\b", dating_text) and not re.search(r"\bV\b", dating_text):
            default_period = "medieval"
        return [
            {
                "label": "A",
                "variant_group": None,
                "period": default_period,
                "lines": [{"index": 0, "text": translit}],
            }
        ]

    sections: list[dict[str, Any]] = []
    for idx, m in enumerate(matches):
        lbl = f"§{m.group(1)}"
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(translit)
        body = translit[start:end].strip()
        if not body:
            continue
        code = m.group(1)
        # Variant readings in Rundata use §P, §Q, §R (or §PA/§QA, §AP/§AQ; bskr_rdm.pdf p. 3).
        variant_group: str | None = None
        if code in ("P", "Q", "R") or code.startswith(("P", "Q", "R")) and len(code) == 2 and code[0] in ("P", "Q", "R"):
            variant_group = code[0]
        elif len(code) == 2 and code[-1] in ("P", "Q", "R"):
            variant_group = code[-1]
        period = explicit.get(lbl, "viking")
        raw_lines = [ln.strip() for ln in body.split("¶") if ln.strip()]
        if not raw_lines:
            raw_lines = [body]
        lines = [{"index": li, "text": ln} for li, ln in enumerate(raw_lines)]
        sections.append(
            {
                "label": lbl,
                "variant_group": variant_group,
                "period": period,
                "lines": lines,
            }
        )
    if not sections:
        sections.append(
            {
                "label": "A",
                "variant_group": None,
                "period": "viking",
                "lines": [{"index": 0, "text": translit}],
            }
        )
    return sections


def split_section_texts(text: str) -> dict[str, list[str]]:
    """Split a RUNTEXT or FVN line into section label -> raw word tokens."""
    matches = list(SEC_RE.finditer(text))
    if not matches:
        toks = _extract_raw_tokens(text)
        return {"A": toks}
    out: dict[str, list[str]] = {}
    for idx, m in enumerate(matches):
        lbl = f"§{m.group(1)}"
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[start:end]
        out[lbl] = _extract_raw_tokens(body)
    return out


PAREN_SEP_CHARS = SEP_ONLY | set("()[]")


def _is_sep_only_token(tok: str) -> bool:
    return bool(tok) and all(c in PAREN_SEP_CHARS for c in tok)


def _extract_raw_tokens(body: str) -> list[str]:
    tokens: list[str] = []
    for tok in re.split(r"[\s·:×¤'+÷¶]+", body):
        t = tok.strip()
        if not t or _is_sep_only_token(t):
            continue
        if t in ("...", "-", "\u2014", "°", "¬"):
            continue
        tokens.append(t)
    return tokens


def strip_fvn_word(raw_fvn: str) -> tuple[str | None, bool]:
    """Strip Rundata FVN punctuation and extract `(clean_fvn, is_name)`.

    Per bskr_rdm.pdf p. 4, leading `"` marks a proper name in FVN.
    """
    t = raw_fvn.strip()
    is_name = False
    while t.startswith('"'):
        is_name = True
        t = t[1:]
    t = t.strip(".,;!?\"'")
    if t.startswith("<") and t.endswith(">"):
        # Untranslated transliterated sequence, not a normalised FVN word.
        return None, is_name
    if t in ("", "?", "(?)", "...", "-", "°"):
        return None, is_name
    # Strip trailing (?) uncertainty marker for display only? Keep exact status in caller.
    return t, is_name


def tokenise_viking(
    translit: str,
    sections: list[dict[str, Any]],
    fvn_body: str,
) -> list[dict[str, Any]]:
    """Tokenise transliteration with byte spans and align FVN tokens per section."""
    fvn_by_sec = split_section_texts(fvn_body)
    sec_period = {s["label"]: s["period"] for s in sections}

    # Build section byte ranges in translit.
    matches = list(SEC_RE.finditer(translit))
    ranges: list[tuple[str, int, int]] = []
    if not matches:
        ranges.append(("A", 0, len(translit)))
    else:
        for idx, m in enumerate(matches):
            lbl = f"§{m.group(1)}"
            start = m.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(translit)
            ranges.append((lbl, start, end))

    tokens: list[dict[str, Any]] = []
    tok_idx = 0
    for lbl, start, end in ranges:
        if lbl not in sec_period:
            continue
        is_viking = sec_period[lbl] == "viking"
        sec_text = translit[start:end]
        # Match contiguous runs of non-whitespace/non-separator chars (keeping | splits separate).
        sec_raw_toks: list[tuple[int, int, str]] = []
        for m in re.finditer(r"[^\s·:×¤'+÷¶|]+", sec_text):
            raw = m.group(0)
            if raw in ("...", "-", "\u2014", "°", "¬") or _is_sep_only_token(raw):
                continue
            cs = start + m.start()
            ce = start + m.end()
            bs = len(translit[:cs].encode("utf-8"))
            be = len(translit[:ce].encode("utf-8"))
            sec_raw_toks.append((bs, be, raw))

        fvn_list = fvn_by_sec.get(lbl, [])
        aligned = len(fvn_list) == len(sec_raw_toks) and len(sec_raw_toks) > 0

        for pos_i, (bs, be, raw) in enumerate(sec_raw_toks):
            fvn_val: str | None = None
            is_name = False
            if is_viking and aligned:
                fvn_val, is_name = strip_fvn_word(fvn_list[pos_i])

            if not is_viking:
                reason = "non_viking_section"
            elif raw.startswith("{") and raw.endswith("}"):
                reason = "latin_script"
            elif raw in ("...", "-", "?", "---", "--"):
                reason = "lacuna"
            elif re.fullmatch(r"[-?.\s]+", raw):
                reason = "lacuna"
            elif "(" in raw or ")" in raw or "[" in raw or "]" in raw or "/" in raw:
                reason = "uncertain_reading"
            else:
                reason = "unmatched_pending"

            tokens.append(
                {
                    "index": tok_idx,
                    "section": lbl,
                    "raw": raw,
                    "span": {"start": bs, "end": be},
                    "normalised": raw.replace("^", "").replace("(", "").replace(")", "").replace("[", "").replace("]", "") or None,
                    "fvn": fvn_val,
                    "is_name": is_name,
                    "links": [],
                    "unlinked_reason": reason,
                }
            )
            tok_idx += 1

    return tokens


def import_viking_archive(zip_path: pathlib.Path, root: pathlib.Path = ROOT) -> dict[str, Any]:
    cfg = json.loads((root / "config" / "viking-age.json").read_text(encoding="utf-8"))
    vocab = imp.load_vocabulary(root / "data" / "vocabulary-sv-en.tsv")
    raw = zip_path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    expected_sha = cfg["sha256"]
    if actual_sha != expected_sha:
        raise ValueError(f"archive SHA-256 mismatch: got {actual_sha}, expected {expected_sha}")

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

    out_dir = root / cfg.get("inscriptions_dir", "inscriptions-viking")
    out_dir.mkdir(parents=True, exist_ok=True)
    for existing in out_dir.glob("*.json"):
        existing.unlink()

    omitted: list[tuple[str, str, str]] = []
    mixed: list[tuple[str, str, list[tuple[str, str]]]] = []
    untranslated: dict[tuple[str, str], int] = collections.Counter()
    variant_counts: dict[str, int] = collections.Counter()
    proto_norse_ids = {p.stem for p in (root / "inscriptions").glob("*.json")}
    seen_ids: set[str] = set()
    selected = 0
    written = 0
    total_tokens = 0
    fvn_aligned_tokens = 0
    name_tokens = 0

    for i in range(1, sh.nrows):
        row = dict(zip(headers, [sh.cell_value(i, c) for c in range(sh.ncols)]))
        sig = str(row["Signum"]).strip()
        per = str(row["Period/Datering"]).strip()
        if not PERIOD_V_RE.search(per):
            continue
        selected += 1

        tx = imp.strip_signum_prefix(rt[i - 1], sig)
        if tx == "°" or not tx or tx == "¬":
            reason = (
                "ornamental_only"
                if tx == "°"
                else ("post_medieval_marker" if tx == "¬" else "empty_transliteration")
            )
            omitted.append((sig, per, reason))
            continue

        base_sig, lost = imp.split_signum_and_flags(sig)
        rec_id = imp.slugify_signum(base_sig)
        if rec_id in proto_norse_ids:
            omitted.append((sig, per, f"already_in_proto_norse_corpus:{rec_id}"))
            continue
        if rec_id in seen_ids:
            omitted.append((sig, per, f"duplicate_id:{rec_id}"))
            continue
        seen_ids.add(rec_id)

        prefix = base_sig.split()[0]
        district = imp.clean_opt(row["Härad"])
        country = infer_viking_country(prefix, district)
        period, year_from, year_to, basis = parse_viking_dating(per)
        sections = parse_viking_sections(per, tx)
        if any(s["period"] != "viking" for s in sections) or period in (
            "proto_norse_and_viking",
            "viking_and_medieval",
        ):
            mixed.append((sig, per, [(s["label"], s["period"]) for s in sections]))

        rune_types_raw = imp.clean_opt(row["Runtyper"])
        rune_variant = parse_rune_variants(rune_types_raw or "")
        if rune_variant:
            for v in rune_variant:
                variant_counts[v] += 1
        else:
            variant_counts["unnamed"] += 1

        style_raw = imp.clean_opt(row["Stilgruppering"])

        fn_body = imp.strip_signum_prefix(fn[i - 1], sig)
        fv_body = imp.strip_signum_prefix(fv[i - 1], sig)
        en_body = imp.strip_signum_prefix(en[i - 1], sig)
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

        tokens = tokenise_viking(tx, sections, fv_body if fv_body and fv_body != "°" else "")
        total_tokens += len(tokens)
        fvn_aligned_tokens += sum(1 for t in tokens if t["fvn"] is not None)
        name_tokens += sum(1 for t in tokens if t["is_name"])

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
                "sections": sections,
                "rune_variant": rune_variant,
                "rune_types_raw": rune_types_raw,
                "style": style_raw,
            },
            "readings": readings,
            "tokens": tokens,
            "source": source_block,
        }

        out_path = out_dir / f"{rec_id}.json"
        out_path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        written += 1

    # Write reports/import-viking.md
    report_lines = [
        "# Viking Age Import Report",
        "",
        f"Source archive: `{cfg['archive']}` (SHA-256 `{cfg['sha256']}`, {cfg['version']}, updated {cfg['updated']}).",
        "Records are selected where `Period/Datering` names `V` (including mixed `U/V` and `V/M` records).",
        "The 278 Proto-Norse records under `inscriptions/` are untouched.",
        "",
        "## Counts",
        "",
        f"- Total rows in `RUNDATA.xls`: {sh.nrows - 1}",
        f"- Rows matching period `V`: {selected}",
        f"- Written to `inscriptions-viking/`: {written}",
        f"- Omitted records: {len(omitted)}",
        f"- Mixed-period records (`U/V`, `V/M`, or per-section period tags): {len(mixed)}",
        f"- Total tokens: {total_tokens}",
        f"- Tokens with aligned `FVN` reading: {fvn_aligned_tokens}",
        f"- Tokens marked as proper names (`\"` in `FVN`): {name_tokens}",
        "",
        "## Explicit rune variants (from Rundata `Runtyper` column only)",
        "",
    ]
    for k, v in sorted(variant_counts.items()):
        report_lines.append(f"- `{k}`: {v}")

    report_lines.extend(["", "## Mixed-period records", "", "| Signum | Period/Datering | Sections |", "| --- | --- | --- |"])
    for sig, per, secs in mixed:
        sec_str = ", ".join(f"`{l}`={p}" for l, p in secs)
        report_lines.append(f"| `{sig}` | {per} | {sec_str} |")

    report_lines.extend(["", "## Omitted records", "", "| Signum | Period/Datering | Reason |", "| --- | --- | --- |"])
    for sig, per, reason in omitted:
        report_lines.append(f"| `{sig}` | {per} | `{reason}` |")

    report_lines.extend(
        [
            "",
            "## Swedish terms left untranslated (not sourced in `data/vocabulary-sv-en.tsv`)",
            "",
            f"Total distinct untranslated terms: {len(untranslated)}. Each record preserves the verbatim Swedish string in `*_sv` and stores `null` in `*_en`.",
            "",
            "| Category | Swedish term | Count |",
            "| --- | --- | --- |",
        ]
    )
    for (cat, sv), cnt in sorted(untranslated.items(), key=lambda x: (-x[1], x[0][0], x[0][1])):
        report_lines.append(f"| `{cat}` | {sv} | {cnt} |")
    report_lines.append("")

    report_path = root / "reports" / "import-viking.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    return {
        "selected": selected,
        "written": written,
        "omitted": len(omitted),
        "mixed": len(mixed),
        "tokens": total_tokens,
        "fvn_aligned": fvn_aligned_tokens,
        "names": name_tokens,
        "variants": dict(variant_counts),
        "untranslated_terms": len(untranslated),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=pathlib.Path, help="Path to official srd2014.zip")
    args = parser.parse_args(argv)
    stats = import_viking_archive(args.archive, ROOT)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
