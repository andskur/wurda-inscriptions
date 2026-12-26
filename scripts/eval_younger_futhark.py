#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Evaluate Younger Futhark spelling rules against official Rundata 3.1 (srd2014.zip).

Verifies the archive SHA-256 against config/source.json, selects clearly read
Viking Age (V) records, aligns 1-to-1 transliteration (RUNTEXT) and normalised
Old West Norse (FVN) tokens, and measures exact and with-alternatives match rates.

Does not copy Rundata records into MPL code repositories; writes aggregate statistics
and a compact report for this ODbL data repository.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import itertools
import json
import pathlib
import re
import unicodedata
import zipfile
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
PERIOD_V_RE = re.compile(r"(?:^|\b)V(?:\b|/|$)")
PURE_YF_RT_RE = re.compile(r"^[fuþoąrkhniastbmlR]+$")
CLEAN_FVN_RE = re.compile(r"^[a-zþðáéíóúýæǽœøǿǫöąʀ]+$")

GOLDEN_SIGNA = [
    # Long-branch (4 explicitly tagged långkvist* plus DR 42 and U 778)
    "DR 42",
    "U 778",
    "Sö 151",
    "Sö 167",
    "Sö 170",
    "N 61",
    # Short-twig (5 explicitly tagged kortkvist)
    "Ög 136",
    "Ög 38",
    "Ög 8",
    "N 29",
    "N 84",
    # Staveless (5 explicitly tagged stavlösa / långkvist och stavlösa)
    "Hs 12",
    "Hs 14",
    "Hs 15",
    "Sö 154",
    "Sö 148",
]


def clean_tokens(text: str) -> list[str]:
    """Split a Rundata RUNTEXT or FVN line into word tokens, stripping dividers."""
    text = re.sub(r"§[A-Z]+", " ", text)
    for ch in "¶|°·:×¤'+÷.,;!?\"":
        text = text.replace(ch, " ")
    return [tok for tok in text.split() if tok not in ("...", "-", "\u2014")]


def normalise_fvn_token(token: str) -> str:
    """Normalise an FVN token to lowercase NFC, mapping Rundata ô to ǫ."""
    return unicodedata.normalize("NFC", token.lower()).replace("ô", "ǫ")


def is_clearly_read_pair(rt_tok: str, fvn_tok: str) -> tuple[bool, str]:
    """Return `(is_clear, normalised_fvn)` for a single aligned token pair."""
    if not PURE_YF_RT_RE.fullmatch(rt_tok):
        return False, ""
    norm = normalise_fvn_token(fvn_tok)
    if not CLEAN_FVN_RE.fullmatch(norm):
        return False, ""
    return True, norm


def _segment_old_norse(word: str) -> list[tuple[str, str]]:
    """Mirror `non.wiktionary` normalisation + segmentation into `(sound, feature)` pairs."""
    w = unicodedata.normalize("NFC", word.lower()).replace("ö", "ǫ").replace("x", "ks")
    segs: list[tuple[str, str]] = []
    i = 0
    while i < len(w):
        if w[i : i + 2] == "ǫ́":
            segs.append(("ɔ", "long"))
            i += 2
        elif w[i : i + 2] == "ą́":
            segs.append(("a", "nasal"))
            i += 2
        else:
            ch = w[i]
            if ch in ("a", "á"):
                segs.append(("a", "oral"))
            elif ch == "ą":
                segs.append(("a", "nasal"))
            elif ch in ("æ", "ǽ"):
                segs.append(("ɛ", "oral"))
            elif ch in ("e", "é"):
                segs.append(("e", "oral"))
            elif ch in ("i", "í"):
                segs.append(("i", "oral"))
            elif ch in ("o", "ó"):
                segs.append(("o", "oral"))
            elif ch in ("u", "ú"):
                segs.append(("u", "oral"))
            elif ch in ("y", "ý"):
                segs.append(("y", "oral"))
            elif ch in ("ø", "ǿ", "œ"):
                segs.append(("ø", "oral"))
            elif ch == "ǫ":
                segs.append(("ɔ", "oral"))
            elif ch == "v":
                segs.append(("w", "oral"))
            elif ch in ("þ", "ð"):
                segs.append(("θ", "oral"))
            elif ch == "h":
                segs.append(("x", "oral"))
            elif ch in ("p", "b", "t", "d", "k", "g", "f", "s", "z", "m", "n", "l", "r", "ʀ", "j"):
                segs.append((ch, "oral"))
            else:
                segs.append((ch, "oral"))
            i += 1
    return segs


VOWEL_SOUNDS = frozenset({"a", "ɛ", "e", "i", "o", "u", "y", "ø", "ɔ"})


def _render_with_toggles(
    segs: list[tuple[str, str]],
    *,
    ok_variant: str | None = None,
    ei_i: bool = False,
    ey_u: bool = False,
    nasal_velar_written: bool = False,
    nasal_nonvelar_omitted: bool = False,
    o_ass: bool = False,
    o_ogonek_variant: str | None = None,
    r_yr: bool = False,
) -> str:
    """Apply the Younger Futhark orthography rules matching `wurda-alphabet`."""
    # Collapse consecutive identical consonants (non.gemination + yf.geminate); vowels never geminate.
    dedup: list[tuple[str, str]] = []
    for snd, feat in segs:
        if snd not in VOWEL_SOUNDS and dedup and dedup[-1] == (snd, feat):
            continue
        dedup.append((snd, feat))

    has_explicit_yr = any(snd == "ʀ" for snd, _ in dedup)

    # Stage cluster: whole-word ok -> auk (variants: uk, ok)
    clust: list[tuple[str, str]] = []
    if len(dedup) == 2 and dedup[0][0] == "o" and dedup[1][0] == "k":
        if ok_variant == "uk":
            return "uk"
        if ok_variant == "ok":
            return "ok"
        return "auk"

    # Stage cluster: z -> t s
    for snd, feat in dedup:
        if snd == "z":
            clust.append(("t", "oral"))
            clust.append(("s", "oral"))
        else:
            clust.append((snd, feat))

    # Stage cluster: word-final r (when word has no explicit ʀ)
    after_r: list[tuple[str, str]] = []
    for idx, (snd, feat) in enumerate(clust):
        if snd == "r" and idx > 0 and idx == len(clust) - 1 and not has_explicit_yr:
            after_r.append(("R" if r_yr else "r", "lit"))
        else:
            after_r.append((snd, feat))

    # Stage cluster: ei / ey diphthongs (left-to-right non-overlapping)
    after_diph: list[tuple[str, str]] = []
    i = 0
    while i < len(after_r):
        if i + 1 < len(after_r) and after_r[i][0] == "e" and after_r[i + 1][0] == "i":
            if ei_i:
                after_diph.append(("i", "lit"))
            else:
                after_diph.append(("a", "lit"))
                after_diph.append(("i", "lit"))
            i += 2
        elif i + 1 < len(after_r) and after_r[i][0] == "e" and after_r[i + 1][0] == "y":
            if ey_u:
                after_diph.append(("u", "lit"))
            else:
                after_diph.append(("a", "lit"))
                after_diph.append(("u", "lit"))
            i += 2
        else:
            after_diph.append(after_r[i])
            i += 1

    # Stage cluster: nasals before stops
    after_nas: list[tuple[str, str]] = []
    for idx, (snd, feat) in enumerate(after_diph):
        nxt = after_diph[idx + 1][0] if idx + 1 < len(after_diph) else None
        if snd == "n" and nxt in ("k", "g"):
            if nasal_velar_written:
                after_nas.append(("n", "lit"))
        elif snd in ("m", "n") and nxt in ("p", "b", "t", "d"):
            if not nasal_nonvelar_omitted:
                after_nas.append((snd, "lit"))
        else:
            after_nas.append((snd, feat))

    # Stage letter: map to standard Younger Futhark transliteration
    out: list[str] = []
    for snd, feat in after_nas:
        if feat == "lit":
            out.append(snd)
        elif snd == "a" and feat == "nasal":
            out.append("o")
        elif snd == "o":
            out.append("o" if o_ass else "u")
        elif snd == "ɔ":
            if o_ogonek_variant == "o":
                out.append("o")
            elif o_ogonek_variant == "u":
                out.append("u")
            else:
                out.append("a")
        elif snd in ("a", "ɛ"):
            out.append("a")
        elif snd in ("u", "y", "ø", "w"):
            out.append("u")
        elif snd in ("i", "e", "j"):
            out.append("i")
        elif snd in ("p", "b"):
            out.append("b")
        elif snd in ("t", "d"):
            out.append("t")
        elif snd in ("k", "g"):
            out.append("k")
        elif snd == "θ":
            out.append("þ")
        elif snd == "x":
            out.append("h")
        elif snd == "r":
            out.append("r")
        elif snd == "ʀ":
            out.append("R")
        else:
            out.append(snd)
    return "".join(out)


def write_younger_futhark(word: str, max_alternatives: int = 16) -> tuple[str, list[str]]:
    """Return `(main_translit, alternative_translits)` matching `wurda-alphabet` rules."""
    segs = _segment_old_norse(word)
    main = _render_with_toggles(segs)
    # Each entry is (replaces_group, kwargs) matching `writer.rs` generate_alternatives.
    choices: list[tuple[str, dict[str, Any]]] = [
        ("ok", {"ok_variant": "uk"}),
        ("ok", {"ok_variant": "ok"}),
        ("r", {"r_yr": True}),
        ("ei", {"ei_i": True}),
        ("ey", {"ey_u": True}),
        ("nv", {"nasal_velar_written": True}),
        ("nnv", {"nasal_nonvelar_omitted": True}),
        ("o", {"o_ass": True}),
        ("og", {"o_ogonek_variant": "o"}),
        ("og", {"o_ogonek_variant": "u"}),
    ]
    seen = {main}
    alts: list[str] = []
    for _, kw in choices:
        if len(alts) >= max_alternatives:
            break
        cand = _render_with_toggles(segs, **kw)
        if cand not in seen:
            seen.add(cand)
            alts.append(cand)
    for (g1, kw1), (g2, kw2) in itertools.combinations(choices, 2):
        if g1 == g2:
            continue
        if len(alts) >= max_alternatives:
            break
        merged = {**kw1, **kw2}
        cand = _render_with_toggles(segs, **merged)
        if cand not in seen:
            seen.add(cand)
            alts.append(cand)
    return main, alts


def _trial_all_nasal_omitted(word: str) -> str:
    """Original stage-1 trial rule baseline (all m/n before stops omitted, ǫ -> u, ok -> uk)."""
    segs = _segment_old_norse(word)
    return _render_with_toggles(
        segs,
        ok_variant="uk",
        o_ogonek_variant="u",
        nasal_nonvelar_omitted=True,
    )


def evaluate_archive(
    zip_path: pathlib.Path,
    source_cfg: dict[str, Any],
    *,
    engine_predictions: dict[str, dict[str, Any]] | None = None,
    engine_rev: str | None = None,
) -> dict[str, Any]:
    """Evaluate all clearly read Viking Age word pairs in `srd2014.zip`."""
    raw = zip_path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    expected_sha = source_cfg["sha256"]
    if actual_sha != expected_sha:
        raise ValueError(f"archive SHA-256 mismatch: got {actual_sha}, expected {expected_sha}")

    import xlrd  # lazy import so unit tests run without xlrd

    with zipfile.ZipFile(zip_path) as zf:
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

    v_records = 0
    runtyper_counts = {"kortkvist": 0, "långkvist": 0, "stavlösa": 0}
    total_tokens = 0
    exact_merged = 0
    alt_merged = 0
    exact_strict = 0
    alt_strict = 0
    trial_exact_merged = 0

    mismatches: collections.Counter[tuple[str, str, str]] = collections.Counter()
    word_counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    r_runar = collections.Counter()
    r_austr = collections.Counter()
    init_r = 0
    init_R = 0
    golden_meta: list[dict[str, str]] = []
    unique_fvn_words: set[str] = set()
    parity_mismatches: list[dict[str, Any]] = []
    parity_checked: set[str] = set()

    sig_idx = headers.index("Signum")
    per_idx = headers.index("Period/Datering")
    rt_idx = headers.index("Runtyper")
    place_idx = headers.index("Plats")
    socken_idx = headers.index("Socken")

    for i in range(1, sh.nrows):
        per = str(sh.cell_value(i, per_idx)).strip()
        if not PERIOD_V_RE.search(per):
            continue
        v_records += 1
        sig = str(sh.cell_value(i, sig_idx)).strip()
        base = " ".join(sig.split()[:2])
        rtyp = str(sh.cell_value(i, rt_idx)).strip()
        rtyp_low = rtyp.lower()
        if "kortkvist" in rtyp_low:
            runtyper_counts["kortkvist"] += 1
        if "långkvist" in rtyp_low:
            runtyper_counts["långkvist"] += 1
        if "stavlös" in rtyp_low:
            runtyper_counts["stavlösa"] += 1

        rline = rt[i - 1][len(sig) :].strip()
        fline = fv[i - 1][len(sig) :].strip()
        eline = en[i - 1][len(sig) :].strip()

        if base in GOLDEN_SIGNA:
            golden_meta.append(
                {
                    "signum": base,
                    "rundata_signum": sig,
                    "runtyper": rtyp or "(unspecified)",
                    "period": per,
                    "place": ", ".join(
                        p
                        for p in (
                            str(sh.cell_value(i, place_idx)).strip(),
                            str(sh.cell_value(i, socken_idx)).strip(),
                        )
                        if p
                    ),
                    "runtext": rline,
                    "fvn": fline,
                    "english": eline,
                }
            )

        # Global r/R stats across Viking Age RUNTEXT (including non-1-to-1 stones).
        clean_rt_body = re.sub(r"§[A-Z]+", " ", rline)
        for tok in clean_tokens(clean_rt_body):
            if PURE_YF_RT_RE.fullmatch(tok):
                if tok.startswith("r"):
                    init_r += 1
                elif tok.startswith("R"):
                    init_R += 1
                if tok in ("runar", "runaR"):
                    r_runar[tok[-1]] += 1
                if tok in ("austr", "austR"):
                    r_austr[tok[-1]] += 1

        # Token-level evaluation on strictly 1-to-1 aligned non-variant records.
        if "§P" in rline or "§Q" in rline:
            continue
        r_toks = clean_tokens(rline)
        f_toks = clean_tokens(fline)
        if len(r_toks) != len(f_toks):
            continue

        for rtok, ftok in zip(r_toks, f_toks):
            ok, norm_fvn = is_clearly_read_pair(rtok, ftok)
            if not ok:
                continue
            total_tokens += 1
            unique_fvn_words.add(norm_fvn)
            word_counts[norm_fvn][rtok] += 1
            py_main, py_alts = write_younger_futhark(norm_fvn)
            if engine_predictions is not None:
                if norm_fvn not in engine_predictions:
                    raise ValueError(f"missing engine prediction for word: {norm_fvn}")
                pred = engine_predictions[norm_fvn]
                main = str(pred["main"])
                alts = [str(a) for a in pred.get("alts", [])]
                if norm_fvn not in parity_checked:
                    parity_checked.add(norm_fvn)
                    if main != py_main or set(alts) != set(py_alts):
                        parity_mismatches.append(
                            {
                                "word": norm_fvn,
                                "engine_main": main,
                                "python_main": py_main,
                                "engine_alts": sorted(alts),
                                "python_alts": sorted(py_alts),
                            }
                        )
            else:
                main, alts = py_main, py_alts
            all_forms = [main, *alts]
            all_merged = {f.replace("R", "r") for f in all_forms}
            rt_merged = rtok.replace("R", "r")

            if main == rtok:
                exact_strict += 1
            if rtok in all_forms:
                alt_strict += 1
            if main.replace("R", "r") == rt_merged:
                exact_merged += 1
            if rt_merged in all_merged:
                alt_merged += 1
            else:
                mismatches[(norm_fvn, main, rtok)] += 1

            trial_main = _trial_all_nasal_omitted(norm_fvn)
            if trial_main.replace("R", "r") == rt_merged:
                trial_exact_merged += 1

    # Preserve requested order of golden_meta.
    order = {s: idx for idx, s in enumerate(GOLDEN_SIGNA)}
    golden_meta.sort(key=lambda item: order.get(item["signum"], 999))

    return {
        "source": source_cfg,
        "viking_age_records": v_records,
        "runtyper_counts": runtyper_counts,
        "total_tokens": total_tokens,
        "exact_merged": exact_merged,
        "alt_merged": alt_merged,
        "exact_strict": exact_strict,
        "alt_strict": alt_strict,
        "trial_exact_merged": trial_exact_merged,
        "r_runar": dict(r_runar),
        "r_austr": dict(r_austr),
        "init_r": init_r,
        "init_R": init_R,
        "stein_top": word_counts["stein"].most_common(10),
        "top_mismatches": [
            {"fvn": fvn, "predicted": pred, "attested": att, "count": cnt}
            for (fvn, pred, att), cnt in mismatches.most_common(30)
        ],
        "golden_inscriptions": golden_meta,
        "unique_fvn_words": sorted(unique_fvn_words),
        "prediction_source": (
            f"wurda-alphabet engine{f' ({engine_rev})' if engine_rev else ''}"
            if engine_predictions is not None
            else "Python rule mirror"
        ),
        "parity_checked_count": len(parity_checked),
        "parity_mismatches": parity_mismatches,
    }


def format_report(data: dict[str, Any]) -> str:
    """Format the empirical Younger Futhark match-rate report as Markdown."""
    src = data["source"]
    n = data["total_tokens"] or 1
    lines = [
        "# Younger Futhark Match-Rate Report",
        "",
        "Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),",
        f"<{src['official_url']}>.",
        "",
        "## Source",
        "",
        f"- Database: {src['database']}",
        f"- Version: {src['version']} (updated {src['updated']})",
        f"- Archive: `{src['archive']}`",
        f"- SHA-256: `{src['sha256']}`",
        f"- Licence: `{src['licence']}`",
        "",
        "## Selection and filtering",
        "",
        "1. Select records from `RUNDATA.xls` where `Period/Datering` matches `\\bV\\b` (Viking Age).",
        "2. Exclude records with parallel variant sections (`§P` / `§Q`).",
        "3. Tokenise `RUNTEXT` and `FVN` after removing section markers (`§...`) and word dividers; keep records where both have the same token count.",
        "4. Keep only clearly read pairs where the `RUNTEXT` token uses pure 16-rune transliteration (`[fuþoąrkhniastbmlR]+`) and the `FVN` token (lowercase NFC, mapping Rundata `ô` to `ǫ`) uses plain Old Norse letters without brackets, slashes, or uncertainty marks.",
        "",
        "## Viking Age corpus counts",
        "",
        f"- Viking Age (`V`) records: **{data['viking_age_records']:,}**",
        f"- Records naming `kortkvist` in `Runtyper`: **{data['runtyper_counts']['kortkvist']}**",
        f"- Records naming `långkvist` in `Runtyper`: **{data['runtyper_counts']['långkvist']}**",
        f"- Records naming `stavlösa` in `Runtyper`: **{data['runtyper_counts']['stavlösa']}**",
        f"- Aligned pure 16-rune token pairs evaluated: **{data['total_tokens']:,}**",
        f"- Distinct normalised FVN words evaluated: **{len(data.get('unique_fvn_words', [])):,}**",
        f"- Prediction source: **{data.get('prediction_source', 'Python rule mirror')}**",
        *(
            [
                f"- Engine/Python parity check: **{data['parity_checked_count']:,}** words checked, **{len(data['parity_mismatches'])}** mismatches"
            ]
            if data.get("parity_checked_count")
            else []
        ),
        "",
        "Note: Rundata names the rune variant for only a small fraction of Viking Age records. Do not use these counts to claim how common a variant was.",
        "",
        "## Match rates",
        "",
        "| Rule set | Comparison | Exact match | With alternatives |",
        "| --- | --- | ---: | ---: |",
        f"| Current rules (split nasal-stop, `ǫ -> a`, word-final `R`, `ok -> auk`) | `r` and `R` merged | {data['exact_merged']:,} / {data['total_tokens']:,} ({100*data['exact_merged']/n:.2f}%) | {data['alt_merged']:,} / {data['total_tokens']:,} ({100*data['alt_merged']/n:.2f}%) |",
        f"| Current rules (split nasal-stop, `ǫ -> a`, word-final `R`, `ok -> auk`) | strict `r` vs `R` | {data['exact_strict']:,} / {data['total_tokens']:,} ({100*data['exact_strict']/n:.2f}%) | {data['alt_strict']:,} / {data['total_tokens']:,} ({100*data['alt_strict']/n:.2f}%) |",
        f"| Trial baseline (all nasal-stop omitted, `ǫ -> u`, `ok -> uk`) | `r` and `R` merged | {data['trial_exact_merged']:,} / {data['total_tokens']:,} ({100*data['trial_exact_merged']/n:.2f}%) | - |",
        "",
        "## Key letter checks in Viking Age `RUNTEXT`",
        "",
        f"- Word-initial `r` vs `R`: `{data['init_r']:,}` `r` vs `{data['init_R']}` `R` (mostly fragments or acrophonic marks)",
        f"- `runar` / `runaR`: {data['r_runar']}",
        f"- `austr` / `austR`: {data['r_austr']}",
        f"- Aligned `stein` top spellings: {', '.join(f'`{k}` ({v})' for k, v in data['stein_top'])}",
        "",
        "## Top 30 mismatches (with `r` and `R` merged, after alternatives)",
        "",
        "Many top differences reflect genuine Viking Age East/West Norse lexical or dialect variation (for example `eptir` written `iftiR`/`aftiR`, `reisti` vs `risþi`, `sinn` vs `sin`), not rule defects.",
        "",
        "| FVN word | Rule prediction | Attested `RUNTEXT` | Count |",
        "| --- | --- | --- | ---: |",
    ]
    for row in data["top_mismatches"]:
        lines.append(f"| `{row['fvn']}` | `{row['predicted']}` | `{row['attested']}` | {row['count']} |")

    lines.extend([
        "",
        "## Selected golden test inscriptions",
        "",
        "Sixteen well-read Viking Age inscriptions verified directly from `srd2014.zip` (4 explicitly tagged `långkvist*` plus `DR 42` and `U 778`, 5 tagged `kortkvist`, and 5 tagged `stavlösa` / `långkvist och stavlösa`):",
        "",
        "| Signum | Rundata `Runtyper` | Period | Place |",
        "| --- | --- | --- | --- |",
    ])
    for item in data["golden_inscriptions"]:
        lines.append(
            f"| `{item['signum']}` | {item['runtyper']} | {item['period']} | {item['place']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=pathlib.Path, help="Path to official srd2014.zip")
    parser.add_argument("--root", type=pathlib.Path, default=ROOT, help="Repository root")
    parser.add_argument("--out", type=pathlib.Path, default=None, help="Output Markdown report path")
    parser.add_argument("--json-out", type=pathlib.Path, default=None, help="Optional JSON summary path")
    parser.add_argument(
        "--dump-words",
        type=pathlib.Path,
        default=None,
        help="Optional path to write the sorted unique FVN word list (one per line)",
    )
    parser.add_argument(
        "--engine-predictions",
        type=pathlib.Path,
        default=None,
        help="Optional JSON map from FVN word to {main, alts} produced by wurda-alphabet",
    )
    parser.add_argument(
        "--engine-rev",
        type=str,
        default=None,
        help="Optional wurda-alphabet commit SHA recorded in the report header",
    )
    parser.add_argument(
        "--allow-parity-mismatch",
        action="store_true",
        help="Do not fail if --engine-predictions differs from the Python fallback model",
    )
    args = parser.parse_args(argv)

    engine_predictions = None
    if args.engine_predictions is not None:
        engine_predictions = json.loads(args.engine_predictions.read_text(encoding="utf-8"))

    source_cfg = json.loads((args.root / "config" / "source.json").read_text(encoding="utf-8"))
    data = evaluate_archive(
        args.archive,
        source_cfg,
        engine_predictions=engine_predictions,
        engine_rev=args.engine_rev,
    )
    if engine_predictions is not None and data["parity_mismatches"] and not args.allow_parity_mismatch:
        sample = json.dumps(data["parity_mismatches"][:10], ensure_ascii=False, indent=2)
        raise SystemExit(
            f"engine/Python parity check failed on {len(data['parity_mismatches'])} word(s):\n{sample}"
        )

    if args.dump_words is not None:
        args.dump_words.parent.mkdir(parents=True, exist_ok=True)
        args.dump_words.write_text(
            "\n".join(data["unique_fvn_words"]) + "\n", encoding="utf-8"
        )

    report = format_report(data)

    out_path = args.out or (args.root / "reports" / "younger-futhark-match-rate.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "viking_age_records": data["viking_age_records"],
                "total_tokens": data["total_tokens"],
                "unique_words": len(data["unique_fvn_words"]),
                "exact_merged": data["exact_merged"],
                "alt_merged": data["alt_merged"],
                "exact_strict": data["exact_strict"],
                "alt_strict": data["alt_strict"],
                "parity_mismatches": len(data["parity_mismatches"]),
                "report": str(out_path),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
