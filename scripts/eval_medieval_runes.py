#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Measure wurda-alphabet medieval-runes write() against carved Rundata spellings.

Reports exact primary match rate, match-within-alternatives rate, and top
differences separately for Norway, Denmark, Sweden, and the North Atlantic.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def region_group(signum: str) -> str:
    prefix = signum.split()[0]
    if prefix == "N":
        return "Norway"
    if prefix == "DR":
        return "Denmark"
    if prefix in {"Vg", "U", "Sm", "Ög", "Sö", "Öl", "Vs", "Vr", "Nä", "D", "Bo", "Gs", "Hs", "Hr", "J", "M", "Ån", "Lp", "Ds"}:
        return "Sweden"
    if prefix in {"GR", "IS", "Or", "FR", "Sh", "IM", "IR", "Sc", "E"}:
        return "North Atlantic"
    return "Other"


def to_norwegian_base_translit(signum: str, raw: str) -> str:
    """Map regional Rundata transliteration onto wurda-alphabet's Norwegian base.

    Source: Rundata 3.1 `bskr_rdm.pdf` pp. 3 and 5 (inspected as page images).
    In Maeshowe (`Or Barnes*`), `o` is ᚮ as elsewhere, `ô` is ᚯ, and `ø` is a
    three-stroke variant of ᚯ (drawn as ᚯ here because Unicode lacks a
    separate code point).
    """
    if signum.startswith("Or Barnes"):
        return "".join({"ô": "ø"}.get(ch, ch) for ch in raw)
    prefix = signum.split()[0]
    if prefix in {"N", "GR", "IS", "Or", "FR", "Sh", "IM", "IR", "Sc", "E"}:
        return raw
    # Standard DK/SE/continent medieval convention: s<->c, y->Y, R->y.
    return "".join({"s": "c", "c": "s", "y": "Y", "R": "y"}.get(ch, ch) for ch in raw)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=pathlib.Path, default=ROOT)
    ap.add_argument("--eval-bin", type=pathlib.Path, required=True)
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "reports" / "medieval-runes-match-rate.md")
    args = ap.parse_args()

    in_dir = args.repo / "inscriptions-medieval"
    samples: list[tuple[str, str, str, str]] = []
    for p in sorted(in_dir.glob("*.json")):
        d = json.loads(p.read_text("utf-8"))
        if d.get("language") not in ("non", "mixed"):
            continue
        sig = d["signum"]
        group = region_group(sig)
        if group == "Other":
            continue
        for tok in d["tokens"]:
            if tok["unlinked_reason"] in ("latin_script", "latin_text", "futhark_row", "lacuna", "uncertain_reading"):
                continue
            if tok["is_name"]:
                continue
            fvn = tok.get("fvn")
            raw = tok["raw"]
            if not fvn or not re.fullmatch(r"[A-Za-zÁÉÍÓÚÝÆØŒǪáéíóúýæøœǫþðÞÐôÔ]+", fvn):
                continue
            clean_raw = re.sub(r"[\^()\[\]]", "", raw)
            if not clean_raw or not re.fullmatch(r"[A-Za-zþðæøôYR]+", clean_raw):
                continue
            samples.append((group, sig, fvn.lower(), to_norwegian_base_translit(sig, clean_raw)))

    payload = "\n".join(json.dumps({"fvn": f, "translit": t}, ensure_ascii=False) for _, _, f, t in samples) + "\n"
    proc = subprocess.run([str(args.eval_bin)], input=payload, text=True, capture_output=True, check=True)
    results = [json.loads(ln) for ln in proc.stdout.splitlines() if ln.strip()]
    assert len(results) == len(samples)

    stats: dict[str, dict[str, int]] = {
        g: {"total": 0, "exact": 0, "in_alts": 0, "empty": 0}
        for g in ("Norway", "Denmark", "Sweden", "North Atlantic")
    }
    diffs: dict[str, collections.Counter[str]] = {
        g: collections.Counter() for g in ("Norway", "Denmark", "Sweden", "North Atlantic")
    }

    for (group, _sig, fvn, _tr), res in zip(samples, results):
        carved = res["carved"]
        primary = res["primary"]
        alts = res["alts"]
        if not carved or not primary:
            stats[group]["empty"] += 1
            continue
        stats[group]["total"] += 1
        if carved == primary:
            stats[group]["exact"] += 1
            stats[group]["in_alts"] += 1
        elif carved in alts:
            stats[group]["in_alts"] += 1
            diffs[group][f"`{fvn}`: predicted `{primary}` vs carved `{carved}` (in alts)"] += 1
        else:
            diffs[group][f"`{fvn}`: predicted `{primary}` vs carved `{carved}`"] += 1

    lines = [
        "# Medieval Runes Match-Rate Evaluation",
        "",
        "Measured with `wurda-alphabet` `e25427b` (`non.medieval-runes`, default Norwegian corpus-majority values `s=ᛌ`, `y=ᛦ`, `v=ᚢ`, `ð=ᚦ`, `e=ᛂ`, `g=ᚵ`, `d=ᛑ`, `p=ᛔ`, `o/ǫ=ᚮ`, `ø/œ=ᚯ`, `æ=ᛅ`, `a=ᛆ`) against clean, non-name, non-Latin FVN-aligned tokens in `inscriptions-medieval/`.",
        "",
        "## Regional transliteration convention rule (from Rundata `bskr_rdm.pdf` pp. 4-5 and corpus check)",
        "",
        "- **Norwegian convention** (`s=ᛌ`, `c=ᛋ`, `y=ᛦ`, `Y=ᚤ`, `o=ᚮ`, `ø=ᚯ`): `N`, `GR`, `IS`, `Or` (non-Maeshowe). Also applied to `FR`, `Sh`, `IM`, `IR`, `Sc`, and `E` for consistency with the engine; Rundata does not specify whether Norwegian or Danish/Swedish shapes were used for `s`/`y` in those six prefixes (and `IR` has 0 medieval records), so the engine adds a note under the runes.",
        "- **Maeshowe convention** (`Or Barnes*`): `o=ᚮ` as elsewhere, `ô=ᚯ`, and `ø` is a three-stroke form of `ᚯ` (`bskr_rdm.pdf` pp. 3 and 5, read as images; drawn as `ᚯ` because Unicode has no separate sign for it, with a note under the runes).",
        "- **Standard medieval convention** (`s=ᛋ`, `c=ᛌ`, `y=ᚤ`, `R=ᛦ`, `o=ᚮ`, `ø=ᚯ`): `DR`, Sweden (`Vg`, `U`, `Sm`, `Ög`, `Sö`, `Öl`, `Vs`, `Vr`, `Nä`, `D`, `Bo`, etc.), continent.",
        "",
        "## Match rates by region",
        "",
        "| Region | Clean tokens | Exact primary match | Match in primary or alternatives |",
        "| --- | ---: | ---: | ---: |",
    ]
    for g in ("Norway", "Denmark", "Sweden", "North Atlantic"):
        s = stats[g]
        tot = s["total"]
        ex_pct = (100.0 * s["exact"] / tot) if tot else 0.0
        alt_pct = (100.0 * s["in_alts"] / tot) if tot else 0.0
        lines.append(f"| {g} | {tot} | {s['exact']} ({ex_pct:.1f}%) | {s['in_alts']} ({alt_pct:.1f}%) |")

    lines.extend([
        "",
        "## Notes on East Norse vs West Norse normalisation",
        "",
        "Rundata's `FVN` file normalises every inscription to strict Old West Norse (for example `stein`, `þenna`, `ǫnd`, `fǫður`, `reykr`). Danish (`DR`) and Swedish inscriptions reflect East Norse sound changes and spelling habits (monophthongised `sten`, unrounded `a` for `ǫ`, long-branch `ᛋ` for `s`, and `æ` for `e`), so exact primary match rates for Denmark and Sweden are lower than for Norway and the North Atlantic.",
        "",
        "## Most frequent differences by region",
        "",
    ])
    for g in ("Norway", "Denmark", "Sweden", "North Atlantic"):
        lines.append(f"### {g}")
        lines.append("")
        for diff, cnt in diffs[g].most_common(15):
            lines.append(f"- {cnt}x {diff}")
        lines.append("")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
