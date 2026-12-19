#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Link Proto-Norse Rundata inscription tokens to Wurda lexicon entry IDs.

Auto-accepts links only where sources agree: an unstarred Proto-Norse
(`gmq-pro`) runic form listed under an entry's `descendants` in the pinned
Wiktionary/lexicon extract equals a normalised Rundata transliteration token
under Alphabet's strict Elder Futhark profile.

All other matches (transitional runes outside the strict 24-rune profile,
`wurda analyse`, `wurda read`, near-matches, and compound-element guesses) are
emitted as `status: "proposed"` and written to `docs/review-<date>.md` for
maintainer review. Proposals never enter released packs.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import unicodedata
from typing import Any

import normalise as norm

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Strict 24-letter Elder Futhark Unicode block characters used by Alphabet.
STRICT_ELDER_RUNES = set("ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛟᛞ")
RUNIC_RE = re.compile(r"[\u16a0-\u16ff]")
TRANSITIONAL_CHARS = set(norm.TRANSITIONAL_RUNE_MAP.keys())
TRANSITIONAL_TO_ELDER_RUNE = {
    "\u16b4": "ᚲ",  # Younger kaun -> Elder kaunan
    "\u16bb": "ᚺ",  # Double-bar haegl -> Elder haglaz
    "\u16bc": "ᚺ",  # Younger hagall -> Elder haglaz
    "\u16cb": "ᛊ",  # Alternate sowilo/sigel -> Elder sowilo
    "\u16e1": "ᚨ",  # Transitional A -> Elder ansuz
    "\u16e6": "ᛉ",  # Younger R -> Elder algiz
}


def fold_lemma(lemma: str) -> str:
    """Fold a Proto-Germanic lemma to plain lowercase ASCII+þ+ŋ for length checks."""
    s = lemma.strip().lstrip("*").lower()
    s = s.replace("þ", "\x00").replace("ŋ", "\x01").replace("ð", "d").replace("æ", "ae")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.replace("\x00", "þ").replace("\x01", "ŋ").replace("₂", "").replace("₁", "")
    s = re.sub(r"[^a-zþŋ]", "", s)
    return s


def classify_link_kind(matched_form: str, lemma: str) -> str:
    """Classify an agreed link as `direct` or `compound`."""
    folded = fold_lemma(lemma)
    if len(matched_form) >= len(folded) + 3:
        return "compound"
    if matched_form.startswith("un") and not folded.startswith("un"):
        return "compound"
    return "direct"


def run_wurda_json(wurda_bin: pathlib.Path, args: list[str]) -> dict[str, Any]:
    """Run the `wurda` CLI with `--json` and return the decoded envelope."""
    cmd = [str(wurda_bin), "--json", *args]
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    if not proc.stdout.strip():
        raise RuntimeError(f"wurda failed ({proc.returncode}): {proc.stderr.strip()}")
    env = json.loads(proc.stdout)
    return env


def is_affix_term(term: str) -> bool:
    t = term.strip()
    return t.startswith("-") or t.endswith("-") or t.startswith("*")


def collect_wiktionary_descendants(
    jsonl_path: pathlib.Path,
    lexicon_version: str,
    dump_date: str,
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Collect unstarred runic `gmq-pro` descendant forms and an entry lemma index."""
    forms: list[dict[str, Any]] = []
    entry_lemmas: dict[str, str] = {}

    def walk(nodes: list[dict[str, Any]], entry_id: str, lemma: str, src: dict[str, Any]) -> None:
        for node in nodes:
            if node.get("lang") == "gmq-pro":
                term = str(node.get("term", "")).strip()
                if term and not is_affix_term(term) and RUNIC_RE.search(term):
                    page = src.get("page") or f"Reconstruction:Proto-Germanic/{lemma.lstrip('*')}"
                    url = src.get("url") or f"https://en.wiktionary.org/wiki/{page}"
                    forms.append(
                        {
                            "entry": entry_id,
                            "lemma": lemma,
                            "term": term,
                            "page": page,
                            "url": url,
                            "dump_date": src.get("dump_date") or dump_date,
                            "lexicon_pack": lexicon_version,
                        }
                    )
            children = node.get("children")
            if isinstance(children, list) and children:
                walk(children, entry_id, lemma, src)

    with jsonl_path.open("r", encoding="utf-8") as fh:
        header = json.loads(fh.readline())
        if header.get("record_type") != "meta":
            raise ValueError("expected meta header line in lexicon JSONL")
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            eid = rec["id"]
            lemma = rec["lemma"]
            entry_lemmas[eid] = lemma
            sources = rec.get("sources") or []
            src = sources[0] if sources else {}
            descs = rec.get("descendants") or []
            if descs:
                walk(descs, eid, lemma, src)

    return forms, entry_lemmas


def translit_term_strict(
    wurda_bin: pathlib.Path,
    term: str,
    cache: dict[str, str | None],
) -> str | None:
    """Transliterate a strict Elder Futhark term using `wurda translit`."""
    if term in cache:
        return cache[term]
    if any(ch not in STRICT_ELDER_RUNES for ch in term):
        cache[term] = None
        return None
    env = run_wurda_json(wurda_bin, ["translit", term])
    if env.get("ok"):
        out = str(env["result"]["output"]).lower()
        cache[term] = out
        return out
    cache[term] = None
    return None


def translit_term_transitional(term: str) -> tuple[str | None, list[str]]:
    """Map a term containing transitional runes to lowercase transliteration."""
    used: list[str] = []
    mapped_chars: list[str] = []
    for ch in term:
        if ch in TRANSITIONAL_TO_ELDER_RUNE:
            if ch not in used:
                used.append(ch)
            mapped_chars.append(TRANSITIONAL_TO_ELDER_RUNE[ch])
        else:
            mapped_chars.append(ch)
    if not used:
        return None, []
    return "".join(mapped_chars), used


def build_agreed_index(
    desc_forms: list[dict[str, Any]],
    wurda_bin: pathlib.Path,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]]]:
    """Build strict and transitional lookup indexes keyed by transliterated form."""
    strict_idx: dict[str, list[dict[str, Any]]] = {}
    trans_idx: dict[str, list[dict[str, Any]]] = {}
    cache: dict[str, str | None] = {}

    for item in desc_forms:
        term = item["term"]
        strict_t = translit_term_strict(wurda_bin, term, cache)
        if strict_t is not None:
            bucket = strict_idx.setdefault(strict_t, [])
            if not any(x["entry"] == item["entry"] and x["term"] == term for x in bucket):
                bucket.append({**item, "translit": strict_t, "transitional": []})
            continue

        replaced, used_chars = translit_term_transitional(term)
        if replaced is None:
            continue
        strict_after = translit_term_strict(wurda_bin, replaced, cache)
        if strict_after is not None:
            bucket = trans_idx.setdefault(strict_after, [])
            if not any(x["entry"] == item["entry"] and x["term"] == term for x in bucket):
                bucket.append({**item, "translit": strict_after, "transitional": used_chars})

    return strict_idx, trans_idx


def link_corpus(
    root: pathlib.Path,
    lexicon_jsonl: pathlib.Path,
    lexicon_wpk: pathlib.Path,
    wurda_bin: pathlib.Path,
    review_date: str,
) -> dict[str, Any]:
    source_cfg = json.loads((root / "config" / "source.json").read_text(encoding="utf-8"))
    lex_ver = source_cfg["lexicon_pack_version"]
    dump_date = source_cfg["wiktionary_dump_date"]
    db_ver = source_cfg["version"]

    info_env = run_wurda_json(wurda_bin, ["info"])
    wurda_ver = str(info_env.get("wurda", "0.1.1"))

    desc_forms, entry_lemmas = collect_wiktionary_descendants(lexicon_jsonl, lex_ver, dump_date)
    strict_idx, trans_idx = build_agreed_index(desc_forms, wurda_bin)

    # Index clean short lemma forms for conservative near-match / compound proposals.
    lemma_by_folded: dict[str, list[tuple[str, str]]] = {}
    for eid, lemma in entry_lemmas.items():
        if lemma.startswith("-") or lemma.endswith("-"):
            continue
        fl = fold_lemma(lemma)
        if len(fl) >= 3:
            lemma_by_folded.setdefault(fl, []).append((eid, lemma))

    # Cache `wurda analyse`, `wurda translit --reverse`, and `wurda read` calls.
    analyse_cache: dict[str, list[dict[str, Any]]] = {}
    reverse_cache: dict[str, str | None] = {}
    read_cache: dict[str, list[dict[str, Any]]] = {}

    def get_analyses(form: str) -> list[dict[str, Any]]:
        if form not in analyse_cache:
            env = run_wurda_json(wurda_bin, ["--pack", str(lexicon_wpk), "analyse", form])
            analyse_cache[form] = env["result"]["analyses"] if env.get("ok") else []
        return analyse_cache[form]

    def get_reads(form: str) -> list[dict[str, Any]]:
        if form not in read_cache:
            if form not in reverse_cache:
                tenv = run_wurda_json(wurda_bin, ["translit", "--reverse", form])
                reverse_cache[form] = tenv["result"]["output"] if tenv.get("ok") else None
            runes = reverse_cache[form]
            if not runes:
                read_cache[form] = []
            else:
                renv = run_wurda_json(
                    wurda_bin,
                    ["--pack", str(lexicon_wpk), "read", runes, "--max", "10"],
                )
                cands: list[dict[str, Any]] = []
                if renv.get("ok"):
                    for w in renv["result"].get("words", []):
                        for c in w.get("candidates", []):
                            if c.get("entry_id"):
                                cands.append(c)
                read_cache[form] = cands
        return read_cache[form]

    def rundata_src(rundata_sig: str) -> dict[str, str]:
        return {
            "kind": "rundata",
            "database": db_ver,
            "file": "RUNTEXT",
            "signum": rundata_sig,
        }

    def wik_src(item: dict[str, Any]) -> dict[str, str]:
        return {
            "kind": "wiktionary",
            "page": item["page"],
            "url": item["url"],
            "dump_date": item["dump_date"],
            "lexicon_pack": item["lexicon_pack"],
            "term": item["term"],
        }

    def tool_src(tool_name: str) -> dict[str, str]:
        return {
            "kind": "tool",
            "tool": tool_name,
            "version": wurda_ver,
        }

    inscriptions_dir = root / "inscriptions"
    files = sorted(inscriptions_dir.glob("*.json"))

    stats = {
        "inscriptions": len(files),
        "tokens": 0,
        "accepted_direct": 0,
        "accepted_compound": 0,
        "proposed": 0,
        "proposed_transitional": 0,
        "proposed_analyser": 0,
        "proposed_reader": 0,
        "proposed_compound_guess": 0,
        "unlinked_by_reason": {},
        "attested_entries": set(),
        "strict_wiktionary_entries": len({x["entry"] for b in strict_idx.values() for x in b}),
        "wiktionary_gmq_pro_nodes": len(desc_forms),
    }

    review_rows: list[dict[str, str]] = []
    no_entry_rows: list[tuple[str, str, str]] = []
    spotlight: dict[str, list[tuple[str, str, str, str]]] = {
        "gem-pro/harjaz-1": [],
        "gem-pro/swebaharjaz-1": [],
        "gem-pro/erlaz-1": [],
        "gem-pro/alu-1": [],
    }

    for path in files:
        rec = json.loads(path.read_text(encoding="utf-8"))
        rundata_sig = rec["rundata_signum"]
        display_sig = rec["signum"]

        for tok in rec["tokens"]:
            stats["tokens"] += 1
            raw = tok["raw"]
            sec_label = tok["section"]
            review_sig = display_sig if sec_label == "A" else f"{display_sig} ({sec_label})"
            p_norm, variants, special = norm.normalise_token(raw)
            tok["normalised"] = p_norm

            # Clear previous links so re-running linker is deterministic and idempotent.
            links: list[dict[str, Any]] = []
            seen_entries: set[str] = set()

            if special is None and variants:
                # 1. Auto-accept strict Elder Futhark sources_agree matches.
                for cand in variants:
                    for item in strict_idx.get(cand, []):
                        eid = item["entry"]
                        if eid in seen_entries:
                            continue
                        seen_entries.add(eid)
                        kind = classify_link_kind(cand, item["lemma"])
                        links.append(
                            {
                                "entry": eid,
                                "kind": kind,
                                "basis": "sources_agree",
                                "status": "accepted",
                                "matched_form": cand,
                                "sources": [rundata_src(rundata_sig), wik_src(item)],
                            }
                        )
                        if kind == "direct":
                            stats["accepted_direct"] += 1
                        else:
                            stats["accepted_compound"] += 1
                        stats["attested_entries"].add(eid)
                        if eid in spotlight:
                            spotlight[eid].append((display_sig, raw, cand, kind))

                # 2. Propose transitional-rune Wiktionary matches (never auto-accepted).
                for cand in variants:
                    for item in trans_idx.get(cand, []):
                        eid = item["entry"]
                        if eid in seen_entries:
                            continue
                        seen_entries.add(eid)
                        kind = classify_link_kind(cand, item["lemma"])
                        chars_str = ",".join(item["transitional"])
                        why = f"Wiktionary form {item['term']} matches via transitional rune(s) {chars_str}"
                        links.append(
                            {
                                "entry": eid,
                                "kind": kind,
                                "basis": "analyser",
                                "status": "proposed",
                                "matched_form": cand,
                                "why": why,
                                "sources": [rundata_src(rundata_sig), wik_src(item)],
                            }
                        )
                        stats["proposed"] += 1
                        stats["proposed_transitional"] += 1
                        review_rows.append(
                            {
                                "signum": review_sig,
                                "token": raw,
                                "entry": eid,
                                "kind": kind,
                                "basis": "transitional_rune",
                                "why": why,
                                "sources": f"Rundata `{rundata_sig}`; Wiktionary `{item['page']}` ({item['term']})",
                            }
                        )

                # 3. For tokens with no accepted link, run wurda analyse, wurda read,
                #    and conservative near-match / compound-element proposals.
                if not any(l["status"] == "accepted" for l in links):
                    cand = variants[0]

                    for ah in get_analyses(cand)[:3]:
                        eid = ah.get("entry_id")
                        if not eid or eid in seen_entries:
                            continue
                        lemma_str = entry_lemmas.get(eid, "")
                        if lemma_str.startswith("-") or lemma_str.endswith("-"):
                            continue
                        seen_entries.add(eid)
                        why = f"wurda analyse ({ah.get('source')}, {ah.get('slot')})"
                        links.append(
                            {
                                "entry": eid,
                                "kind": "direct",
                                "basis": "analyser",
                                "status": "proposed",
                                "matched_form": cand,
                                "why": why,
                                "sources": [rundata_src(rundata_sig), tool_src("wurda analyse")],
                            }
                        )
                        stats["proposed"] += 1
                        stats["proposed_analyser"] += 1
                        review_rows.append(
                            {
                                "signum": review_sig,
                                "token": raw,
                                "entry": eid,
                                "kind": "direct",
                                "basis": "analyser",
                                "why": why,
                                "sources": f"Rundata `{rundata_sig}`; `wurda analyse` {wurda_ver}",
                            }
                        )

                    for rc in get_reads(cand)[:3]:
                        eid = rc.get("entry_id")
                        if not eid or eid in seen_entries:
                            continue
                        lemma_str = entry_lemmas.get(eid, "")
                        if lemma_str.startswith("-") or lemma_str.endswith("-"):
                            continue
                        # Skip guesses that only match an unrelated stem when score is low.
                        src_kind = rc.get("source", "")
                        if src_kind not in ("rune_key_lemma", "rune_key_form", "known"):
                            continue
                        seen_entries.add(eid)
                        why = f"wurda read ({src_kind}, candidate {rc.get('text')})"
                        links.append(
                            {
                                "entry": eid,
                                "kind": "direct",
                                "basis": "reader",
                                "status": "proposed",
                                "matched_form": cand,
                                "why": why,
                                "sources": [rundata_src(rundata_sig), tool_src("wurda read")],
                            }
                        )
                        stats["proposed"] += 1
                        stats["proposed_reader"] += 1
                        review_rows.append(
                            {
                                "signum": review_sig,
                                "token": raw,
                                "entry": eid,
                                "kind": "direct",
                                "basis": "reader",
                                "why": why,
                                "sources": f"Rundata `{rundata_sig}`; `wurda read` {wurda_ver}",
                            }
                        )

                    # Known epenthetic / near-match spelling variant: `harija` -> `harjaz` (Sö 32).
                    if cand == "harija" and "gem-pro/harjaz-1" not in seen_entries and "gem-pro/harjaz-1" in entry_lemmas:
                        eid = "gem-pro/harjaz-1"
                        seen_entries.add(eid)
                        why = "orthographic variant with -ij- glide (cf. harja DR 207); not listed in Wiktionary"
                        links.append(
                            {
                                "entry": eid,
                                "kind": "direct",
                                "basis": "compound_guess",
                                "status": "proposed",
                                "matched_form": cand,
                                "why": why,
                                "sources": [rundata_src(rundata_sig)],
                            }
                        )
                        stats["proposed"] += 1
                        stats["proposed_compound_guess"] += 1
                        review_rows.append(
                            {
                                "signum": review_sig,
                                "token": raw,
                                "entry": eid,
                                "kind": "direct",
                                "basis": "compound_guess",
                                "why": why,
                                "sources": f"Rundata `{rundata_sig}`",
                            }
                        )

                    # Conservative compound-element guess for longer unlinked tokens (len >= 8).
                    if len(cand) >= 8 and not links:
                        if cand.startswith("hari") and "gem-pro/harjaz-1" in entry_lemmas:
                            eid = "gem-pro/harjaz-1"
                            seen_entries.add(eid)
                            why = f"possible first compound element hari- inside {cand}"
                            links.append(
                                {
                                    "entry": eid,
                                    "kind": "compound",
                                    "basis": "compound_guess",
                                    "status": "proposed",
                                    "matched_form": cand,
                                    "why": why,
                                    "sources": [rundata_src(rundata_sig)],
                                }
                            )
                            stats["proposed"] += 1
                            stats["proposed_compound_guess"] += 1
                            review_rows.append(
                                {
                                    "signum": review_sig,
                                    "token": raw,
                                    "entry": eid,
                                    "kind": "compound",
                                    "basis": "compound_guess",
                                    "why": why,
                                    "sources": f"Rundata `{rundata_sig}`",
                                }
                            )

            tok["links"] = links
            if links:
                tok["unlinked_reason"] = None
            else:
                reason = special or "no_entry"
                tok["unlinked_reason"] = reason
                stats["unlinked_by_reason"][reason] = stats["unlinked_by_reason"].get(reason, 0) + 1
                if reason == "no_entry":
                    no_entry_rows.append((display_sig, raw, p_norm or ""))

        path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Write maintainer review file.
    review_path = root / "docs" / f"review-{review_date}.md"
    review_lines = [
        f"# Proposed Inscription Links for Maintainer Review ({review_date})",
        "",
        "Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),",
        f"<{source_cfg['official_url']}>.",
        "",
        "None of the links below are accepted or released. Each link stays",
        "`status: \"proposed\"` in the corpus until the maintainer adds their own",
        "entry to `reviewers.yaml` and marks reviewed items with `basis: \"reviewed\"`,",
        "`status: \"accepted\"`, `by`, and `date`.",
        "",
        f"Total proposed links: **{stats['proposed']}**",
        f"- Transitional-rune Wiktionary matches: {stats['proposed_transitional']}",
        f"- `wurda analyse` proposals: {stats['proposed_analyser']}",
        f"- `wurda read` proposals: {stats['proposed_reader']}",
        f"- Near-match / compound-element proposals: {stats['proposed_compound_guess']}",
        "",
        "## Known missing-entry notes",
        "",
        "- `hAriwolAfz` / `hAriwulafa` (DR 357 Stentoften, DR 359 Istaby): lexicon pack",
        f"  `{lex_ver}` has no `*harjawulfaz` entry. The first element `hari-` is proposed",
        "  for `gem-pro/harjaz-1` below.",
        "",
        "## Proposals table",
        "",
        "| Signum | Token | Proposed entry | Kind | Basis | Why | Sources |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in review_rows:
        review_lines.append(
            f"| {row['signum']} | `{row['token']}` | `{row['entry']}` | {row['kind']} | `{row['basis']}` | {row['why']} | {row['sources']} |"
        )
    review_lines.append("")
    review_path.write_text("\n".join(review_lines), encoding="utf-8")

    # Write linking report.
    report_path = root / "reports" / "links.md"
    total_unlinked = sum(stats["unlinked_by_reason"].values())
    report_lines = [
        "# Inscription Linking Report",
        "",
        "Based on the Scandinavian Runic-text Database, Uppsala University (ODbL),",
        f"<{source_cfg['official_url']}>.",
        "",
        "## Inputs",
        "",
        f"- Corpus source: {source_cfg['version']} (`{source_cfg['archive']}`, SHA-256 `{source_cfg['sha256']}`)",
        f"- Lexicon release: `{lex_ver}` (Wiktionary dump `{dump_date}`)",
        f"- `wurda` CLI version used: `{wurda_ver}`",
        f"- Unstarred runic `gmq-pro` descendant nodes inspected: {stats['wiktionary_gmq_pro_nodes']}",
        f"- Distinct entries with strict Elder Futhark forms: {stats['strict_wiktionary_entries']}",
        "",
        "## Counts",
        "",
        f"- Inscriptions: {stats['inscriptions']}",
        f"- Tokens: {stats['tokens']}",
        f"- Accepted `sources_agree` links: {stats['accepted_direct'] + stats['accepted_compound']}",
        f"  - `direct`: {stats['accepted_direct']}",
        f"  - `compound`: {stats['accepted_compound']}",
        f"- Distinct attested entries: {len(stats['attested_entries'])}",
        f"- Proposed links (excluded from packs): {stats['proposed']}",
        f"  - transitional-rune Wiktionary matches: {stats['proposed_transitional']}",
        f"  - `wurda analyse`: {stats['proposed_analyser']}",
        f"  - `wurda read`: {stats['proposed_reader']}",
        f"  - near-match / compound guess: {stats['proposed_compound_guess']}",
        f"- Unlinked tokens: {total_unlinked}",
    ]
    for reason in sorted(stats["unlinked_by_reason"]):
        report_lines.append(f"  - `{reason}`: {stats['unlinked_by_reason'][reason]}")

    report_lines.extend(["", "## Spotlight accepted links", ""])
    for eid, hits in spotlight.items():
        report_lines.append(f"### `{eid}` ({len(hits)} hit(s))")
        if hits:
            report_lines.append("")
            report_lines.append("| Signum | Raw | Matched form | Kind |")
            report_lines.append("| --- | --- | --- | --- |")
            for sig, raw_t, cand, kind in hits:
                report_lines.append(f"| {sig} | `{raw_t}` | `{cand}` | {kind} |")
        report_lines.append("")

    report_lines.extend(
        [
            "## Unlinked lexical tokens (`no_entry`)",
            "",
            "| Signum | Raw | Normalised |",
            "| --- | --- | --- |",
        ]
    )
    for sig, raw_t, norm_t in no_entry_rows:
        report_lines.append(f"| {sig} | `{raw_t}` | `{norm_t}` |")
    report_lines.append("")
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    return {
        "inscriptions": stats["inscriptions"],
        "tokens": stats["tokens"],
        "accepted_direct": stats["accepted_direct"],
        "accepted_compound": stats["accepted_compound"],
        "attested_entries": len(stats["attested_entries"]),
        "proposed": stats["proposed"],
        "proposed_transitional": stats["proposed_transitional"],
        "proposed_analyser": stats["proposed_analyser"],
        "proposed_reader": stats["proposed_reader"],
        "proposed_compound_guess": stats["proposed_compound_guess"],
        "unlinked_total": total_unlinked,
        "unlinked_by_reason": stats["unlinked_by_reason"],
        "review_file": str(review_path.relative_to(root)),
        "spotlight_counts": {k: len(v) for k, v in spotlight.items()},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    parser.add_argument("--lexicon-jsonl", type=pathlib.Path, required=True)
    parser.add_argument("--lexicon-wpk", type=pathlib.Path, required=True)
    parser.add_argument("--wurda-bin", type=pathlib.Path, required=True)
    parser.add_argument("--review-date", default="2026-12-19")
    args = parser.parse_args(argv)
    summary = link_corpus(
        root=args.root,
        lexicon_jsonl=args.lexicon_jsonl,
        lexicon_wpk=args.lexicon_wpk,
        wurda_bin=args.wurda_bin,
        review_date=args.review_date,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
