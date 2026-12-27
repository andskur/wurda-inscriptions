#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Link medieval Rundata FVN words to Old Norse lexicon entries.

Every accepted link MUST come from `data/medieval-words.tsv`, whose entries were
compared against Rundata's English translations. Unique dictionary matches are
never auto-accepted on their own, and agent-made links never set `reviewed`.

Tokens excluded from linking:
- Any token in an inscription whose `language` is `"latin"`.
- Any token marked `latin_script` (Latin capitals in `{ }`), `latin_text`, or
  `futhark_row`.
- Any token marked `uncertain_reading`, or whose raw transliteration or FVN
  form contains uncertainty/restoration markers (`()`, `[]`, `?`, `<>`, `...`,
  `--`).
- Any token without a clean normalised FVN word.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import random
import re
import unicodedata
from typing import Any

BASIS_ACCEPTED = "translated_word_list"
BASIS_PROPOSED = "fvn_analyse_ambiguous"
BASIS_NAME_PROPOSED = "fvn_name_unmatched"
EXCLUDED_REASONS = frozenset(
    {"latin_script", "latin_text", "futhark_row", "latin_inscription", "uncertain_reading"}
)
CLEAN_WORD_RE = re.compile(r"^[a-záéíóúýæøœǫþð]+$", re.IGNORECASE)
UNREAD_RAW_RE = re.compile(r"[-?/{}<>()\[\]]|\.\.\.")

WordList = dict[tuple[str, bool], list[tuple[frozenset[str], str]]]


def norm_fvn(token: str, is_name: bool = False) -> str:
    text = unicodedata.normalize("NFC", token.strip()).replace("ô", "ǫ").replace("Ô", "Ǫ")
    return text if is_name else text.lower()


def is_uncertain_or_supplied(raw: str, fvn: str) -> bool:
    if any(ch in fvn for ch in "()[]?<>\"§"):
        return True
    if "..." in fvn or "..." in raw or "--" in raw:
        return True
    if UNREAD_RAW_RE.search(raw):
        return True
    return False


def load_word_list(path: pathlib.Path) -> WordList:
    words: WordList = collections.defaultdict(list)
    lines = [
        ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")
    ]
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) < 6:
            raise ValueError(f"{path}: expected 6 tab-separated columns, got {len(parts)}: {line!r}")
        fvn, kind, signa, entry, _lemma, _meaning = parts[:6]
        if kind not in ("word", "name"):
            raise ValueError(f"{path}: unknown kind {kind!r}")
        only = frozenset(s.strip() for s in signa.split(",") if s.strip())
        key = norm_fvn(fvn, is_name=(kind == "name"))
        words[(key, kind == "name")].append((only, entry))
    return words


def find_word_list_entry(words: WordList, fvn: str, is_name: bool, signum: str) -> str | None:
    key = norm_fvn(fvn, is_name=is_name)
    rows = words.get((key, is_name), [])
    entries = {entry for only, entry in rows if not only or signum in only}
    return entries.pop() if len(entries) == 1 else None


def load_lexicon_index(
    jsonl_path: pathlib.Path,
) -> tuple[str, dict[str, dict[str, Any]], dict[str, set[str]]]:
    entries: dict[str, dict[str, Any]] = {}
    by_form: dict[str, set[str]] = collections.defaultdict(set)
    pack_version = "unknown"
    with jsonl_path.open(encoding="utf-8") as fh:
        for line in fh:
            obj = json.loads(line)
            if obj.get("record_type") == "meta" or "data_version" in obj:
                pack_version = str(obj.get("data_version", pack_version))
                continue
            if obj.get("record_type") != "entry":
                continue
            eid = obj["id"]
            hw = obj.get("headword", obj.get("lemma", ""))
            lemma = hw["text"] if isinstance(hw, dict) else hw
            url = f"https://en.wiktionary.org/wiki/{lemma}"
            dump_date = "2026-10-01"
            for src in obj.get("sources") or []:
                if src.get("kind") == "wiktionary":
                    if src.get("url"):
                        url = src["url"]
                    if src.get("dump_date"):
                        dump_date = src["dump_date"]
                    break
            entries[eid] = {
                "id": eid,
                "lemma": lemma,
                "pos": obj.get("pos", ""),
                "url": url,
                "dump_date": dump_date,
            }
            by_form[norm_fvn(lemma)].add(eid)
            for fm in obj.get("forms", []):
                txt = fm.get("form", fm.get("text", "")) if isinstance(fm, dict) else str(fm)
                if txt:
                    by_form[norm_fvn(txt)].add(eid)
    return pack_version, entries, by_form


def make_link(
    eid: str,
    entry: dict[str, Any],
    rundata_signum: str,
    pack_version: str,
    matched_form: str,
    status: str,
    basis: str,
    why: str,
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


def decide_token(
    tok: dict[str, Any],
    language: str,
    signum: str,
    word_list: WordList,
    entries: dict[str, dict[str, Any]],
    by_form: dict[str, set[str]],
) -> tuple[str, str | None, list[str]]:
    """Return (status, reason_or_basis, candidate_entry_ids)."""
    if language == "latin":
        return ("excluded", tok.get("unlinked_reason") or "latin_text", [])
    existing_reason = tok.get("unlinked_reason")
    if existing_reason in EXCLUDED_REASONS:
        return ("excluded", existing_reason, [])
    fvn = tok.get("fvn")
    raw = tok.get("raw") or ""
    if not fvn:
        return ("unlinked", existing_reason or "unmatched_pending", [])
    if is_uncertain_or_supplied(raw, fvn):
        return ("excluded", "uncertain_reading", [])
    is_name = bool(tok.get("is_name"))
    key = norm_fvn(fvn, is_name=is_name)
    if not CLEAN_WORD_RE.fullmatch(key):
        return ("unlinked", existing_reason or "unmatched_pending", [])

    # N A248 "Þórir á. Miserere mín." pairs Latin "Miserere" with "mín": leave unlinked.
    if signum == "N A248" and norm_fvn(fvn, is_name=is_name) == "mín":
        return ("excluded", "latin_text", [])

    # Only pairs verified in medieval-words.tsv are accepted.
    wl_entry = find_word_list_entry(word_list, fvn, is_name, signum)
    if wl_entry is not None and wl_entry in entries:
        return ("accepted", BASIS_ACCEPTED, [wl_entry])

    # Never auto-accept unique matches; propose only.
    cands = sorted(by_form.get(key.lower(), set()))
    if is_name:
        propn = [eid for eid in cands if entries.get(eid, {}).get("pos") == "PROPN"]
        if propn:
            return ("proposed", BASIS_NAME_PROPOSED, propn)
        return ("unlinked", "name_unmatched", [])

    non_propn = [eid for eid in cands if entries.get(eid, {}).get("pos") != "PROPN"]
    if non_propn:
        return ("proposed", BASIS_PROPOSED, non_propn)
    return ("unlinked", "no_entry", [])


def link_directory(
    in_dir: pathlib.Path,
    word_list_path: pathlib.Path,
    lexicon_jsonl: pathlib.Path,
    write: bool = False,
) -> tuple[collections.Counter[str], list[dict[str, Any]], dict[str, set[str]]]:
    words = load_word_list(word_list_path)
    pack_version, entries, by_form = load_lexicon_index(lexicon_jsonl)
    stats: collections.Counter[str] = collections.Counter()
    accepted_records: list[dict[str, Any]] = []
    entry_inscs: dict[str, set[str]] = collections.defaultdict(set)
    linked_inscs: set[str] = set()

    for path in sorted(in_dir.glob("*.json")):
        rec = json.loads(path.read_text(encoding="utf-8"))
        stats["records"] += 1
        language = rec.get("language") or "unknown"
        signum = rec["signum"]
        rundata_signum = rec.get("rundata_signum") or signum
        eng = next((r["text"] for r in rec.get("readings", []) if r["kind"] == "english"), "")
        fvn_txt = next((r["text"] for r in rec.get("readings", []) if r["kind"] == "fvn"), "")
        rec_has_link = False

        for tok in rec.get("tokens", []):
            stats["words"] += 1
            status, basis, cands = decide_token(tok, language, signum, words, entries, by_form)
            if status == "accepted":
                eid = cands[0]
                matched = norm_fvn(tok["fvn"], is_name=bool(tok.get("is_name")))
                stats["accepted"] += 1
                rec_has_link = True
                entry_inscs[eid].add(signum)
                accepted_records.append(
                    {
                        "signum": signum,
                        "file": path.name,
                        "token_index": tok["index"],
                        "raw": tok["raw"],
                        "fvn": tok["fvn"],
                        "is_name": bool(tok.get("is_name")),
                        "entry": eid,
                        "lemma": entries[eid]["lemma"],
                        "pos": entries[eid]["pos"],
                        "english": eng,
                        "fvn_reading": fvn_txt,
                    }
                )
                if write:
                    tok["links"] = [
                        make_link(
                            eid,
                            entries[eid],
                            rundata_signum,
                            pack_version,
                            matched,
                            "accepted",
                            BASIS_ACCEPTED,
                            "verified against Rundata English translation in data/medieval-words.tsv",
                        )
                    ]
                    tok["unlinked_reason"] = None
            elif status == "proposed":
                matched = norm_fvn(tok["fvn"], is_name=bool(tok.get("is_name")))
                stats["proposed"] += 1
                stats["proposed_names" if tok.get("is_name") else "proposed_common"] += 1
                if write:
                    why = (
                        "proper-name candidate; verify manually against translation"
                        if tok.get("is_name")
                        else "lexicon match not yet verified in data/medieval-words.tsv"
                    )
                    tok["links"] = [
                        make_link(
                            eid,
                            entries[eid],
                            rundata_signum,
                            pack_version,
                            matched,
                            "proposed",
                            basis or BASIS_PROPOSED,
                            why,
                        )
                        for eid in cands
                    ]
                    tok["unlinked_reason"] = None
            elif status == "excluded":
                stats["excluded"] += 1
                stats[f"excluded_{basis}"] += 1
                if write:
                    tok["links"] = []
                    tok["unlinked_reason"] = basis
            else:
                stats["unlinked"] += 1
                stats["unlinked_names" if tok.get("is_name") else "unlinked_common"] += 1
                if write:
                    tok["links"] = []
                    tok["unlinked_reason"] = basis

        if rec_has_link:
            linked_inscs.add(signum)
        if write:
            path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    stats["linked_inscriptions"] = len(linked_inscs)
    stats["distinct_entries"] = len(entry_inscs)
    return stats, accepted_records, entry_inscs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--in-dir", type=pathlib.Path, required=True)
    parser.add_argument("--words", type=pathlib.Path, required=True)
    parser.add_argument("--lexicon", type=pathlib.Path, required=True)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--sample-seed", type=int, default=20261225)
    parser.add_argument("--dump-samples", type=pathlib.Path, default=None)
    args = parser.parse_args()

    stats, accepted, entry_inscs = link_directory(
        args.in_dir, args.words, args.lexicon, write=args.write
    )
    rare = [r for r in accepted if len(entry_inscs[r["entry"]]) < 10]
    freq = [r for r in accepted if len(entry_inscs[r["entry"]]) >= 10]
    print(f"records={stats['records']} words={stats['words']}")
    print(
        f"accepted={stats['accepted']} entries={stats['distinct_entries']} "
        f"inscriptions_with_link={stats['linked_inscriptions']}"
    )
    print(
        f"proposed={stats['proposed']} (common={stats['proposed_common']}, names={stats['proposed_names']})"
    )
    print(
        f"unlinked={stats['unlinked']} (common={stats['unlinked_common']}, names={stats['unlinked_names']})"
    )
    print(f"excluded={stats['excluded']}")
    for k, v in sorted(stats.items()):
        if k.startswith("excluded_"):
            print(f"  {k}={v}")
    print(
        f"pool_rare(<10 inscs/entry)={len(rare)} ({len({r['entry'] for r in rare})} entries) | "
        f"pool_freq(>=10 inscs/entry)={len(freq)} ({len({r['entry'] for r in freq})} entries)"
    )

    if args.dump_samples:
        args.dump_samples.mkdir(parents=True, exist_ok=True)
        rng = random.Random(args.sample_seed)
        s_rare = rng.sample(rare, min(200, len(rare)))
        s_freq = rng.sample(freq, min(100, len(freq)))
        (args.dump_samples / "sample-200-rare.json").write_text(
            json.dumps(s_rare, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.dump_samples / "sample-100-frequent.json").write_text(
            json.dumps(s_freq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Wrote samples ({len(s_rare)} rare, {len(s_freq)} freq) to {args.dump_samples}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
