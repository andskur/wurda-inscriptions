#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Link the carved words on Gotland's inscriptions to Old Norse dictionary words.

Looking a word up by its form alone is not safe here: Rundata's `sál` (soul) is also a form of
`salr` (hall), and `hér` (here) of `herr` (army). So the links come from a word list,
`data/gotland-words.tsv`, whose lines were compared with Rundata's own translation.

A carved word is linked when
- Rundata's Old West Norse text has a word at the same position, without a mark of doubt or a
  supplied part,
- every rune of the carved word was read, now or in the older source that Rundata cites, and
- the word list has exactly one entry for that word on that inscription.

A word without such a link keeps what `scripts/link_viking_age.py` found for it, so run that script first.
Its links can have the same basis, so `why` names the word list that a link comes from.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys
from typing import Any

import import_gotland as imp_g
import import_viking_age as imp_v

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = pathlib.Path("data") / "gotland-words.tsv"
FOLDERS = ("inscriptions-gotland", "inscriptions-viking")
BASIS = "translated_word_list"
WHY = f"verified against Rundata English translation in {WORDS.as_posix()}"
CLEAN_WORD_RE = re.compile(r"[^\W\d_]+")
UNREAD_RE = re.compile(r"[-?/{}<>]|\.\.\.")

WordList = dict[tuple[str, bool], list[tuple[frozenset[str], str]]]


def load_words(path: pathlib.Path) -> WordList:
    """Read the word list: (word, is it a name) to its inscriptions and entry."""
    words: WordList = collections.defaultdict(list)
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
    for line in lines[1:]:
        fvn, kind, signa, entry, _lemma, _meaning = line.split("\t")
        if kind not in ("word", "name"):
            raise ValueError(f"{path}: unknown kind {kind!r}")
        only = frozenset(s.strip() for s in signa.split(",") if s.strip())
        words[(fvn, kind == "name")].append((only, entry))
    return words


def find_entry(words: WordList, fvn: str, is_name: bool, signum: str) -> str | None:
    """The one entry for a word on an inscription, or `None`."""
    key = fvn.replace("ô", "ǫ")
    rows = words.get((key if is_name else key.lower(), is_name), [])
    entries = {entry for only, entry in rows if not only or signum in only}
    return entries.pop() if len(entries) == 1 else None


def link_record(rec: dict[str, Any], words: WordList) -> collections.Counter[str]:
    """Set the links of one record in place."""
    counts: collections.Counter[str] = collections.Counter()
    translit = rec["inscription"]["transliteration"]
    raw_bytes = translit.encode("utf-8")
    fvn_text = next((r["text"] for r in rec["readings"] if r["kind"] == "fvn"), "")
    aligned = imp_g.align(translit, fvn_text)
    for tok in rec["tokens"]:
        counts["words"] += 1
        tok["links"] = [ln for ln in tok["links"] if ln.get("why") != WHY]
        start = len(raw_bytes[: tok["span"]["start"]].decode("utf-8"))
        word, is_name = imp_v.strip_fvn_word(aligned[start]) if start in aligned else (None, False)
        if word is not None:
            tok["fvn"], tok["is_name"] = word, is_name
        if UNREAD_RE.search(tok["raw"]):
            tok["unlinked_reason"] = tok["unlinked_reason"] or "uncertain_reading"
            counts["not_fully_read"] += 1
            continue
        if word is None or not CLEAN_WORD_RE.fullmatch(word):
            tok["unlinked_reason"] = tok["unlinked_reason"] or "unmatched_pending"
            counts["no_certain_normalised_word"] += 1
            continue
        entry = find_entry(words, word, is_name, rec["signum"])
        if entry is None:
            if not tok["links"]:
                tok["unlinked_reason"] = "no_entry"
            counts["names_without_entry" if is_name else "not_in_word_list"] += 1
            continue
        tok["links"] = [
            {
                "entry": entry,
                "kind": "direct",
                "basis": BASIS,
                "status": "accepted",
                "matched_form": word,
                "why": WHY,
                "sources": [
                    {
                        "kind": "rundata",
                        "database": rec["source"]["version"],
                        "file": "FVN",
                        "signum": rec["rundata_signum"],
                    }
                ],
            }
        ]
        tok["unlinked_reason"] = None
        counts["linked"] += 1
    return counts


def link(root: pathlib.Path) -> dict[str, Any]:
    words = load_words(root / WORDS)
    totals: dict[str, collections.Counter[str]] = {}
    entries: collections.Counter[str] = collections.Counter()
    missing: collections.Counter[str] = collections.Counter()
    for folder in FOLDERS:
        total = totals.setdefault(folder, collections.Counter())
        for path in sorted((root / folder).glob("g-*.json")):
            rec = json.loads(path.read_text(encoding="utf-8"))
            total.update(link_record(rec, words))
            total["inscriptions"] += 1
            total["with_links"] += any(ln.get("why") == WHY for t in rec["tokens"] for ln in t["links"])
            for tok in rec["tokens"]:
                entries.update(ln["entry"] for ln in tok["links"] if ln.get("why") == WHY)
                if tok["unlinked_reason"] == "no_entry" and not tok["is_name"]:
                    missing[tok["fvn"]] += 1
            path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(root / "reports" / "links-gotland.md", totals, entries, missing)
    return {"folders": totals, "dictionary_words": len(entries)}


def write_report(
    path: pathlib.Path,
    totals: dict[str, collections.Counter[str]],
    entries: collections.Counter[str],
    missing: collections.Counter[str],
) -> None:
    keys = sorted({k for t in totals.values() for k in t})
    lines = [
        "# Links from Gotland's Inscriptions to Old Norse Words",
        "",
        f"The links come from `{WORDS.as_posix()}`. The rule is described in `scripts/link_gotland.py`.",
        "",
        "| | " + " | ".join(f"`{f}/`" for f in totals) + " |",
        "| --- |" + " --- |" * len(totals),
        *(f"| {k.replace('_', ' ')} | " + " | ".join(str(t[k]) for t in totals.values()) + " |" for k in keys),
        "",
        f"Dictionary words with at least one link: {len(entries)}",
        "",
        "## Most frequent",
        "",
        "| Entry | Carved words |",
        "| --- | --- |",
        *(f"| `{e}` | {n} |" for e, n in sorted(entries.items(), key=lambda x: (-x[1], x[0]))[:30]),
        "",
        "## Normalised words without a line in the word list",
        "",
        "Latin words, words that Rundata leaves open, and words the dictionary does not have.",
        "",
        ", ".join(f"{w} ({n})" for w, n in sorted(missing.items(), key=lambda x: (-x[1], x[0]))),
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    print(json.dumps(link(parser.parse_args(argv).root), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
