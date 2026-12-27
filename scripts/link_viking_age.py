#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Link Viking Age Rundata FVN words to Old Norse lexicon entries.

Rules (measured against Rundata ENGLISH translations; 98% acceptance gate):
- Skip sections whose period is not 'viking' (for example Proto-Norse sections).
- Skip uncertain or supplied tokens: FVN containing any of []?<> or '...', or
  raw transliteration containing '...', '--', or any of ()[]?.
- Normalise FVN token: NFC lowercase, strip surrounding punctuation, replace ô -> ǫ.
- Query `wurda --lang non --json analyse <norm>` (excluding source == 'guess')
  and combine with exact-lemma lookups from the lexicon JSONL.
- Compound-prefix-drop filter: drop candidate entries where
  len(fold(lemma)) - len(fold(norm)) > 2 and folded lemma does not share the
  first 2 characters with folded token (prevents Fenrisúlfr matching ulfr).
- Proper names (`is_name == True`): never link to a common noun. PROPN
  candidates are emitted as `proposed` only (basis `fvn_name_unmatched`), because
  exact-lemma PROPN matching scored 20/21 (95.24% < 98%) in two separate manual
  samples due to Old Norse weak masculine/feminine oblique collisions (for
  example Gunni -> Gunnr, acc. Helga [of Helgi] -> Helga).
- Common words (`is_name == False`):
  - Unique non-guess candidate whose lemma or stored form matches `norm`
    diacritic-exactly -> `accepted`, basis `fvn_analyse_unique`, kind `direct`.
  - Unique candidate matching only after diacritic folding -> `proposed`, basis
    `fvn_analyse_ambiguous`.
  - Multiple candidates -> `proposed`, basis `fvn_analyse_ambiguous` (all
    candidates recorded; never guesses).
  - Zero candidates -> `unlinked_reason = "no_entry"`.
- Agent-made links never set `basis = "reviewed"`, `by`, or `date`.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import pathlib
import random
import subprocess
import unicodedata
from typing import Any


def norm_fvn(token: str) -> str:
    return unicodedata.normalize("NFC", token.strip().lower()).replace("ô", "ǫ")


def fold_diacritics(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text.lower())
    out = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    return (
        out.replace("þ", "th")
        .replace("ð", "d")
        .replace("æ", "ae")
        .replace("œ", "oe")
        .replace("ø", "o")
        .replace("ǫ", "o")
        .replace("ǿ", "o")
        .replace("ʀ", "r")
    )


def strip_fvn_punct(token: str) -> str:
    return token.strip(".,;:!?()[]{}'\"«»„“”…")


def is_uncertain_or_supplied(raw: str, fvn: str) -> bool:
    if any(ch in fvn for ch in "[]?<>"):
        return True
    if "..." in fvn or "..." in raw or "--" in raw:
        return True
    if any(ch in raw for ch in "()[]?"):
        return True
    return False


def is_compound_prefix_drop(lemma: str, norm: str) -> bool:
    fl = fold_diacritics(lemma)
    fn = fold_diacritics(norm)
    return (len(fl) - len(fn) > 2) and not fl.startswith(fn[:2])


def load_pack_index(
    jsonl_path: pathlib.Path,
) -> tuple[str, dict[str, dict[str, Any]], dict[str, list[str]], dict[str, set[str]]]:
    by_lemma_exact: dict[str, list[str]] = collections.defaultdict(list)
    by_form_exact: dict[str, set[str]] = collections.defaultdict(set)
    entries: dict[str, dict[str, Any]] = {}
    pack_version = "unknown"
    with jsonl_path.open(encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            rt = rec.get("record_type")
            if rt == "meta":
                pack_version = str(rec.get("data_version", pack_version))
                continue
            if rt != "entry":
                continue
            eid = rec["id"]
            lemma = rec["lemma"]
            pos = rec.get("pos")
            gloss = ""
            for sense in (rec.get("senses") or [])[:1]:
                for gl in (sense.get("glosses") or [])[:1]:
                    gloss = gl.get("text", "")
                    break
            url = f"https://en.wiktionary.org/wiki/{lemma}"
            dump_date = "2026-10-01"
            for src in rec.get("sources") or []:
                if src.get("kind") == "wiktionary":
                    if src.get("url"):
                        url = src["url"]
                    if src.get("dump_date"):
                        dump_date = src["dump_date"]
                    break
            entries[eid] = {
                "id": eid,
                "lemma": lemma,
                "pos": pos,
                "gloss": gloss,
                "url": url,
                "dump_date": dump_date,
            }
            by_lemma_exact[norm_fvn(lemma)].append(eid)
            for frm in rec.get("forms") or []:
                val = frm.get("form")
                if val:
                    by_form_exact[norm_fvn(val)].add(eid)
    return pack_version, entries, by_lemma_exact, by_form_exact


def load_word_list(path: pathlib.Path) -> dict[tuple[str, bool], list[tuple[frozenset[str], str]]]:
    """Read data/viking-words.tsv: (fvn, is_name) -> [(signa_set, entry_id)]."""
    words: dict[tuple[str, bool], list[tuple[frozenset[str], str]]] = collections.defaultdict(list)
    if not path.exists():
        return words
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) < 4:
            raise ValueError(f"{path}: malformed row {line!r}")
        fvn, kind, signa, entry = parts[0], parts[1], parts[2], parts[3]
        if kind not in ("word", "name"):
            raise ValueError(f"{path}: unknown kind {kind!r}")
        only = frozenset(s.strip() for s in signa.split(",") if s.strip())
        key_word = norm_fvn(fvn)
        words[(key_word, kind == "name")].append((only, entry))
    return words


def lookup_word_list(
    words: dict[tuple[str, bool], list[tuple[frozenset[str], str]]],
    norm: str,
    is_name: bool,
    signum: str,
) -> str | None:
    """Return the unique verified entry ID for (norm, is_name, signum), or None."""
    rows = words.get((norm, is_name), [])
    if not rows:
        return None
    # Specific signum matches override unscoped defaults when both exist.
    specific = {entry for only, entry in rows if only and signum in only}
    if len(specific) == 1:
        return next(iter(specific))
    if len(specific) > 1:
        return None
    general = {entry for only, entry in rows if not only}
    if len(general) == 1:
        return next(iter(general))
    return None


def is_diacritic_exact(
    norm: str, eid: str, entry: dict[str, Any], by_form_exact: dict[str, set[str]]
) -> bool:
    return norm_fvn(entry["lemma"]) == norm or eid in by_form_exact.get(norm, ())


def decide_token(
    norm: str,
    is_name: bool,
    analyse_hits: list[dict[str, Any]],
    exact_lemmas: list[str],
    entries: dict[str, dict[str, Any]],
    by_form_exact: dict[str, set[str]],
    *,
    signum: str = "",
    word_list: dict[tuple[str, bool], list[tuple[frozenset[str], str]]] | None = None,
) -> tuple[str, str, list[str], str]:
    """Return (status, basis, candidate_entry_ids, why).

    Only pairs verified against Rundata's English translations in `data/viking-words.tsv`
    are accepted (`basis = "translated_word_list"`). A unique dictionary match is never
    accepted automatically, because the true lemma may lack stored forms.
    """
    if word_list is not None:
        verified = lookup_word_list(word_list, norm, is_name, signum)
        if verified is not None and verified in entries:
            return (
                "accepted",
                "translated_word_list",
                [verified],
                "verified against Rundata English translation in data/viking-words.tsv",
            )

    cand_ids: set[str] = set()
    for hit in analyse_hits:
        eid = hit.get("entry_id")
        if eid in entries and not is_compound_prefix_drop(entries[eid]["lemma"], norm):
            cand_ids.add(eid)
    for eid in exact_lemmas:
        if eid in entries and not is_compound_prefix_drop(entries[eid]["lemma"], norm):
            cand_ids.add(eid)

    if is_name:
        propn_ids = sorted(eid for eid in cand_ids if entries[eid]["pos"] == "PROPN")
        if propn_ids:
            return (
                "proposed",
                "fvn_name_unmatched",
                propn_ids,
                f"proper name not in verified word list ({len(propn_ids)} PROPN candidate(s))",
            )
        return ("unlinked", "name_unmatched", [], "no PROPN candidate in pack")

    if not cand_ids:
        return ("unlinked", "no_entry", [], "no non-guess candidate in pack")

    ordered = sorted(cand_ids)
    exact_ids = [
        eid for eid in ordered if is_diacritic_exact(norm, eid, entries[eid], by_form_exact)
    ]
    return (
        "proposed",
        "fvn_analyse_ambiguous",
        ordered,
        f"not in verified word list ({len(ordered)} candidate(s), {len(exact_ids)} diacritic-exact)",
    )


def make_link_obj(
    eid: str,
    entry: dict[str, Any],
    status: str,
    basis: str,
    matched_form: str,
    why: str,
    rundata_signum: str,
    pack_version: str,
) -> dict[str, Any]:
    return {
        "entry": eid,
        "kind": "direct",
        "basis": basis,
        "status": status,
        "matched_form": matched_form,
        "why": why,
        "sources": [
            {
                "kind": "rundata",
                "database": "Rundata 3.1",
                "file": "FVN",
                "signum": rundata_signum,
            },
            {
                "kind": "wiktionary",
                "page": entry["lemma"],
                "url": entry["url"],
                "dump_date": entry["dump_date"],
                "lexicon_pack": pack_version,
                "term": entry["lemma"],
            },
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--jsonl", type=pathlib.Path, required=True)
    ap.add_argument("--pack", type=pathlib.Path, required=True)
    ap.add_argument("--wurda-bin", type=pathlib.Path, required=True)
    ap.add_argument("--cache", type=pathlib.Path, required=True)
    ap.add_argument("--words-tsv", type=pathlib.Path)
    ap.add_argument("--sample-out", type=pathlib.Path)
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--sample-size", type=int, default=200)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--write", action="store_true", help="Write links into inscriptions-viking/*.json")
    args = ap.parse_args()

    repo = args.repo.resolve()
    vdir = repo / "inscriptions-viking"
    files = sorted(vdir.glob("*.json"))
    words_path = args.words_tsv if args.words_tsv else repo / "data" / "viking-words.tsv"
    word_list = load_word_list(words_path)
    pack_version, entries, by_lemma_exact, by_form_exact = load_pack_index(args.jsonl)

    records: list[tuple[pathlib.Path, dict[str, Any]]] = []
    unique_norms: set[str] = set()
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        records.append((path, data))
        sec_periods = {s["label"]: s["period"] for s in data["inscription"]["sections"]}
        for tok in data["tokens"]:
            if sec_periods.get(tok["section"]) != "viking":
                continue
            fvn = tok.get("fvn")
            if not fvn or is_uncertain_or_supplied(tok["raw"], fvn):
                continue
            clean = strip_fvn_punct(fvn)
            if clean:
                unique_norms.add(norm_fvn(clean))

    if args.cache.exists():
        analyse_cache: dict[str, list[dict[str, Any]]] = json.loads(
            args.cache.read_text(encoding="utf-8")
        )
    else:
        analyse_cache = {}

    todo = sorted(n for n in unique_norms if n not in analyse_cache)
    if todo:
        def query_one(norm: str) -> tuple[str, list[dict[str, Any]]]:
            res = subprocess.run(
                [str(args.wurda_bin), "--pack", str(args.pack), "--lang", "non", "--json", "analyse", norm],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                return norm, []
            try:
                payload = json.loads(res.stdout)
                hits = (payload.get("result") or {}).get("analyses", [])
                return norm, [
                    {
                        "entry_id": h["entry_id"],
                        "lemma": h.get("lemma"),
                        "slot": h.get("slot"),
                        "source": h.get("source"),
                    }
                    for h in hits
                    if h.get("entry_id") and h.get("source") != "guess"
                ]
            except json.JSONDecodeError:
                return norm, []

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            for norm, hits in ex.map(query_one, todo):
                analyse_cache[norm] = hits
        args.cache.parent.mkdir(parents=True, exist_ok=True)
        args.cache.write_text(
            json.dumps(analyse_cache, ensure_ascii=False, sort_keys=True), encoding="utf-8"
        )

    counts: collections.Counter[str] = collections.Counter()
    accepted_types: set[str] = set()
    proposed_counts: collections.Counter[tuple[str, bool, str]] = collections.Counter()
    proposed_cands: dict[tuple[str, bool, str], list[str]] = {}
    unlinked_word_counts: collections.Counter[str] = collections.Counter()
    accepted_occurrences: list[dict[str, Any]] = []
    inscriptions_with_accepted = 0

    for path, data in records:
        sec_periods = {s["label"]: s["period"] for s in data["inscription"]["sections"]}
        english = next((r["text"] for r in data.get("readings", []) if r["kind"] == "english"), "")
        fvn_full = next((r["text"] for r in data.get("readings", []) if r["kind"] == "fvn"), "")
        has_accepted = False

        for tok in data["tokens"]:
            counts["total_tokens"] += 1
            if sec_periods.get(tok["section"]) != "viking":
                tok["links"] = []
                tok["unlinked_reason"] = "non_viking_section"
                counts["non_viking_section"] += 1
                continue
            fvn = tok.get("fvn")
            if not fvn:
                tok["links"] = []
                if tok.get("unlinked_reason") is None:
                    tok["unlinked_reason"] = "unmatched_pending"
                counts["no_fvn_aligned"] += 1
                continue
            if "/" in tok["raw"] or "/" in fvn or is_uncertain_or_supplied(tok["raw"], fvn):
                tok["links"] = []
                tok["unlinked_reason"] = (
                    "lacuna"
                    if ("..." in tok["raw"] or "--" in tok["raw"] or "..." in fvn)
                    else "uncertain_reading"
                )
                counts["skipped_uncertain_or_supplied"] += 1
                continue
            clean = strip_fvn_punct(fvn)
            if not clean:
                tok["links"] = []
                tok["unlinked_reason"] = "non_lexical"
                counts["non_lexical"] += 1
                continue

            norm = norm_fvn(clean)
            is_name = bool(tok.get("is_name"))
            status, basis, cands, why = decide_token(
                norm,
                is_name,
                analyse_cache.get(norm, []),
                by_lemma_exact.get(norm, []),
                entries,
                by_form_exact,
                signum=data["signum"],
                word_list=word_list,
            )

            if status == "accepted":
                eid = cands[0]
                tok["links"] = [
                    make_link_obj(
                        eid,
                        entries[eid],
                        "accepted",
                        basis,
                        clean,
                        why,
                        data["rundata_signum"],
                        pack_version,
                    )
                ]
                tok["unlinked_reason"] = None
                counts["accepted_tokens"] += 1
                accepted_types.add(norm)
                has_accepted = True
                accepted_occurrences.append(
                    {
                        "id": data["id"],
                        "signum": data["signum"],
                        "section": tok["section"],
                        "token_index": tok["index"],
                        "raw": tok["raw"],
                        "fvn": fvn,
                        "norm": norm,
                        "basis": basis,
                        "entry_id": eid,
                        "lemma": entries[eid]["lemma"],
                        "pos": entries[eid]["pos"],
                        "gloss": entries[eid]["gloss"][:120],
                        "fvn_context": fvn_full[:180],
                        "english": english[:240],
                    }
                )
            elif status == "proposed":
                tok["links"] = [
                    make_link_obj(
                        eid,
                        entries[eid],
                        "proposed",
                        basis,
                        clean,
                        why,
                        data["rundata_signum"],
                        pack_version,
                    )
                    for eid in cands
                ]
                tok["unlinked_reason"] = None
                counts["proposed_tokens"] += 1
                if is_name:
                    counts["proposed_name_tokens"] += 1
                else:
                    counts["proposed_word_tokens"] += 1
                key = (norm, is_name, basis)
                proposed_counts[key] += 1
                proposed_cands[key] = cands
            else:
                tok["links"] = []
                tok["unlinked_reason"] = "name_unmatched" if is_name else "no_entry"
                counts["unlinked_tokens"] += 1
                if is_name:
                    counts["unlinked_name_tokens"] += 1
                else:
                    counts["unlinked_word_tokens"] += 1
                    unlinked_word_counts[norm] += 1

        if has_accepted:
            inscriptions_with_accepted += 1
        if args.write:
            path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

    summary = {
        "pack_version": pack_version,
        "records": len(records),
        "inscriptions_with_accepted_links": inscriptions_with_accepted,
        "accepted_types": len(accepted_types),
        "counts": dict(sorted(counts.items())),
        "top_proposed": [
            {
                "norm": norm,
                "is_name": is_name,
                "basis": basis,
                "count": cnt,
                "candidates": [
                    f"{eid} ({entries[eid]['lemma']}/{entries[eid]['pos']})"
                    for eid in proposed_cands[(norm, is_name, basis)]
                ],
            }
            for (norm, is_name, basis), cnt in proposed_counts.most_common()
        ],
        "top_unlinked_words": [
            {"norm": norm, "count": cnt} for norm, cnt in unlinked_word_counts.most_common(100)
        ],
    }

    if args.sample_out:
        rng = random.Random(args.seed)
        sample = rng.sample(
            accepted_occurrences, min(args.sample_size, len(accepted_occurrences))
        )
        args.sample_out.parent.mkdir(parents=True, exist_ok=True)
        args.sample_out.write_text(
            json.dumps({"summary": summary, "sample": sample}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps({k: v for k, v in summary.items() if k not in ("top_proposed", "top_unlinked_words")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
