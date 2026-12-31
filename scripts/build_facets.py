#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Build and validate facets.json from the six signed Wurda inscription packs.

Delegates all classification rules directly to `wurda-web/scripts/inscriptionFacets.mjs`
and its committed tables (`scripts/data/object-groups.json` and
`scripts/data/latin-inscriptions.json`). No facet rules are duplicated in Python.

Usage:
    python3 scripts/build_facets.py \\
        --wurda-web /path/to/wurda-web \\
        --wasm-dir /path/to/wurda-web/src/wasm/pkg/nodejs \\
        --lexicon-pack /path/to/wurda-lexicon-gem-pro-2026.10.01-3.wpk \\
        --pack scandinavia=/path/to/wurda-inscriptions-2026.12.20-1.wpk \\
        --pack continental=/path/to/wurda-inscriptions-continental-2026.12.27-1.wpk \\
        --pack old-english=/path/to/wurda-inscriptions-old-english-2026.12.26-1.wpk \\
        --pack viking-age=/path/to/wurda-inscriptions-viking-age-2026.12.25-4.wpk \\
        --pack medieval=/path/to/wurda-inscriptions-medieval-2026.12.25-4.wpk \\
        --pack gotland-medieval=/path/to/wurda-inscriptions-gotland-medieval-2026.12.25-4.wpk \\
        --compare /path/to/live-facets.json \\
        --out-dir /path/to/out
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
from typing import Any

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED_COUNT = 6690

NODE_DRIVER = r"""
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const config = JSON.parse(process.argv[1]);
const facetsModuleUrl = pathToFileURL(
  path.join(config.wurdaWeb, "scripts", "inscriptionFacets.mjs"),
).href;
const {
  buildInscriptionsFacets,
  loadLatinIds,
  loadObjectGroupsTable,
} = await import(facetsModuleUrl);

const require = createRequire(import.meta.url);
const { Wurda } = require(path.join(config.wasmDir, "wurda_wasm.js"));

const lexBytes = new Uint8Array(fs.readFileSync(config.lexiconPack));
const records = [];
const packSummaries = [];

for (const entry of config.packs) {
  const bytes = new Uint8Array(fs.readFileSync(entry.path));
  const core = Wurda.withInscriptionsPacks([lexBytes], [bytes]);
  try {
    const infoEnv = core.info();
    const packInfo = infoEnv.ok
      ? infoEnv.result.inscriptions_packs?.[0] ?? infoEnv.result.inscriptions_pack
      : null;
    const listEnv = core.inscriptions();
    if (!listEnv.ok) {
      throw new Error(`inscriptions() failed for ${entry.corpus}: ${listEnv.error.message}`);
    }
    let count = 0;
    for (const summary of listEnv.result.inscriptions) {
      const fullEnv = core.inscription(summary.id);
      if (!fullEnv.ok) {
        throw new Error(`inscription("${summary.id}") failed: ${fullEnv.error.message}`);
      }
      records.push({
        ...fullEnv.result,
        corpus: fullEnv.result.corpus ?? entry.corpus ?? summary.corpus ?? null,
      });
      count += 1;
    }
    packSummaries.push({
      corpus: entry.corpus,
      file: path.basename(entry.path),
      data_version: packInfo?.data_version ?? null,
      count,
    });
  } finally {
    core.free();
  }
}

const objectGroupsTable = loadObjectGroupsTable(config.wurdaWeb);
const latinIds = loadLatinIds(config.wurdaWeb);
const { payload, stats, unmappedObjectTypes } = buildInscriptionsFacets(records, {
  objectGroupsTable,
  latinIds,
});

process.stdout.write(
  JSON.stringify({ payload, stats, unmappedObjectTypes, packSummaries }),
);
"""


def validate_facets_document(doc: Any, root: pathlib.Path = ROOT) -> list[str]:
    """Validate a facets JSON document against schemas/facets.schema.json and check index bounds."""
    schema_path = root / "schemas" / "facets.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    errors: list[str] = []
    for err in sorted(validator.iter_errors(doc), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"schema: {loc}: {err.message}")
    if errors:
        return errors

    limits = (
        ("regions", len(doc["regions"])),
        ("subregions", len(doc["subregions"])),
        ("objects", len(doc["objects"])),
        ("materials", len(doc["materials"])),
    )
    for rec_id, tup in doc["entries"].items():
        for idx, (name, upper) in enumerate(limits):
            if tup[idx] >= upper:
                errors.append(f"entry {rec_id}: {name} index {tup[idx]} out of range (0..{upper - 1})")
    return errors


def decode_facets_entries(doc: dict[str, Any]) -> dict[str, tuple[str, str, str, str, int]]:
    """Expand dictionary-encoded facet entries into comparable string tuples."""
    regions = doc["regions"]
    subregions = doc["subregions"]
    objects = doc["objects"]
    materials = doc["materials"]
    return {
        rec_id: (
            regions[tup[0]],
            subregions[tup[1]],
            objects[tup[2]],
            materials[tup[3]],
            tup[4],
        )
        for rec_id, tup in doc["entries"].items()
    }


def compare_facets_documents(actual: dict[str, Any], expected: dict[str, Any]) -> list[str]:
    """Compare two facets documents semantically for every inscription ID."""
    left = decode_facets_entries(actual)
    right = decode_facets_entries(expected)
    diffs: list[str] = []

    only_left = sorted(set(left.keys()) - set(right.keys()))
    only_right = sorted(set(right.keys()) - set(left.keys()))
    if only_left:
        diffs.append(f"extra ids in actual ({len(only_left)}): {only_left[:10]}")
    if only_right:
        diffs.append(f"missing ids from actual ({len(only_right)}): {only_right[:10]}")

    for rec_id in sorted(set(left.keys()) & set(right.keys())):
        if left[rec_id] != right[rec_id]:
            diffs.append(f"mismatch for {rec_id}: actual={left[rec_id]!r} expected={right[rec_id]!r}")
            if len(diffs) >= 20:
                break
    return diffs


def write_facets_output(doc: dict[str, Any], out_dir: pathlib.Path) -> tuple[pathlib.Path, str, int]:
    """Write compact facets.json (matching JS JSON.stringify) and facets.json.sha256."""
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    out_path = out_dir / "facets.json"
    out_path.write_bytes(raw)
    sha_path = out_dir / "facets.json.sha256"
    sha_path.write_text(f"{digest}  facets.json\n", encoding="utf-8")
    return out_path, digest, len(raw)


def _parse_pack_arg(value: str) -> dict[str, str]:
    if "=" not in value:
        raise argparse.ArgumentTypeError(f"Expected CORPUS=PATH, got {value!r}")
    corpus, raw_path = value.split("=", 1)
    corpus = corpus.strip()
    path = pathlib.Path(raw_path).resolve()
    if not corpus or not path.is_file():
        raise argparse.ArgumentTypeError(f"Invalid pack entry {value!r}: file not found or empty corpus")
    return {"corpus": corpus, "path": str(path)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build facets.json via wurda-web/scripts/inscriptionFacets.mjs.")
    parser.add_argument("--wurda-web", type=pathlib.Path, required=True, help="Path to wurda-web checkout")
    parser.add_argument("--wasm-dir", type=pathlib.Path, required=True, help="Path to Node WASM package directory")
    parser.add_argument("--lexicon-pack", type=pathlib.Path, required=True, help="Path to Proto-Germanic lexicon .wpk")
    parser.add_argument("--pack", type=_parse_pack_arg, action="append", required=True, help="CORPUS=PATH for each inscription pack")
    parser.add_argument("--expected-count", type=int, default=EXPECTED_COUNT, help="Expected total inscription count")
    parser.add_argument("--compare", type=pathlib.Path, default=None, help="Compare output against a reference facets JSON file")
    parser.add_argument("--out-dir", type=pathlib.Path, required=True, help="Output directory for facets.json and facets.json.sha256")
    args = parser.parse_args(argv)

    config = {
        "wurdaWeb": str(args.wurda_web.resolve()),
        "wasmDir": str(args.wasm_dir.resolve()),
        "lexiconPack": str(args.lexicon_pack.resolve()),
        "packs": args.pack,
    }
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", NODE_DRIVER, json.dumps(config)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr, file=sys.stderr, end="")
        return proc.returncode
    result = json.loads(proc.stdout)
    payload = result["payload"]
    unmapped = result.get("unmappedObjectTypes", [])

    errors = validate_facets_document(payload, ROOT)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    count = len(payload["entries"])
    if args.expected_count and count != args.expected_count:
        print(f"ERROR: expected {args.expected_count} entries, got {count}", file=sys.stderr)
        return 1

    if unmapped:
        print(f"ERROR: unmapped object_type_en values: {unmapped}", file=sys.stderr)
        return 1

    if args.compare is not None:
        reference = json.loads(args.compare.read_text(encoding="utf-8"))
        diffs = compare_facets_documents(payload, reference)
        if diffs:
            for diff in diffs:
                print(f"ERROR: compare: {diff}", file=sys.stderr)
            return 1

    out_path, digest, size = write_facets_output(payload, args.out_dir)
    print(f"Wrote {out_path} ({size} bytes, sha256={digest}, entries={count})")
    for summary in result.get("packSummaries", []):
        print(
            f"  - {summary['corpus']}: {summary['file']} "
            f"(version={summary['data_version']}, count={summary['count']})"
        )
    if args.compare is not None:
        print(f"Verified exact match on all {count} ids against {args.compare.name}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
