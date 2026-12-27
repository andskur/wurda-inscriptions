#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Validate wurda-inscriptions records, reviewer registry, and source metadata."""

from __future__ import annotations

import json
import pathlib
import sys
from typing import Any

import yaml
from jsonschema import Draft202012Validator

import import_rundata as imp
from photos import validate_photos

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_validator(schema_path: pathlib.Path) -> Draft202012Validator:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def check_schema(
    path: pathlib.Path,
    validator: Draft202012Validator,
    data: Any,
    errors: list[str],
) -> None:
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"{path}: {loc}: {err.message}")


# Folders of the medieval corpora with their configuration files.
MEDIEVAL_CORPORA = (("inscriptions-medieval", "medieval.json"), ("inscriptions-gotland", "gotland-medieval.json"))


def validate_repo(root: pathlib.Path = ROOT) -> list[str]:
    errors: list[str] = []

    reviewers_schema = load_validator(root / "schemas" / "reviewers.schema.json")
    inscription_schema = load_validator(root / "schemas" / "inscription.schema.json")

    reviewers_path = root / "reviewers.yaml"
    reviewers_data = yaml.safe_load(reviewers_path.read_text(encoding="utf-8"))
    check_schema(reviewers_path, reviewers_schema, reviewers_data, errors)
    known_reviewers: set[str] = set()
    if isinstance(reviewers_data, dict) and isinstance(reviewers_data.get("reviewers"), dict):
        known_reviewers = set(reviewers_data["reviewers"].keys())

    source_path = root / "config" / "source.json"
    source_meta = json.loads(source_path.read_text(encoding="utf-8"))
    expected_sha = source_meta.get("sha256")
    if not isinstance(expected_sha, str) or len(expected_sha) != 64:
        errors.append(f"{source_path}: sha256 must be a 64-character lowercase hex string")

    vocab_path = root / "data" / "vocabulary-sv-en.tsv"
    vocab: dict[tuple[str, str], str] = {}
    if not vocab_path.is_file():
        errors.append(f"{vocab_path}: missing vocabulary table")
    else:
        try:
            vocab = imp.load_vocabulary(vocab_path)
        except ValueError as exc:
            errors.append(str(exc))

    inscriptions_dir = root / "inscriptions"
    files = sorted(inscriptions_dir.glob("*.json")) if inscriptions_dir.is_dir() else []
    if not files:
        errors.append(f"{inscriptions_dir}: no inscription JSON files found")
        return errors

    errors.extend(
        _validate_corpus_dir(
            files,
            inscription_schema,
            expected_sha,
            vocab,
            known_reviewers,
            require_vocab_en=True,
        )
    )

    viking_dir = root / "inscriptions-viking"
    if viking_dir.is_dir():
        viking_files = sorted(viking_dir.glob("*.json"))
        if viking_files:
            proto_ids = {p.stem for p in (root / "inscriptions").glob("*.json")}
            for vf in viking_files:
                if vf.stem in proto_ids:
                    errors.append(
                        f"{vf}: id '{vf.stem}' also appears in inscriptions/ (corpora must not share IDs)"
                    )
            viking_cfg_path = root / "config" / "viking-age.json"
            viking_sha = expected_sha
            if viking_cfg_path.is_file():
                viking_sha = json.loads(viking_cfg_path.read_text(encoding="utf-8")).get("sha256")
            errors.extend(
                _validate_corpus_dir(
                    viking_files,
                    inscription_schema,
                    viking_sha,
                    vocab,
                    known_reviewers,
                    require_vocab_en=False,
                )
            )

    taken = {p.stem for d in ("inscriptions", "inscriptions-viking") for p in (root / d).glob("*.json")}
    for folder, config in MEDIEVAL_CORPORA:
        med_files = sorted((root / folder).glob("*.json"))
        if not med_files:
            continue
        for mf in med_files:
            if mf.stem in taken:
                errors.append(
                    f"{mf}: id '{mf.stem}' also appears in another corpus (corpora must not share IDs)"
                )
        taken.update(p.stem for p in med_files)
        med_cfg_path = root / "config" / config
        med_sha = expected_sha
        if med_cfg_path.is_file():
            med_sha = json.loads(med_cfg_path.read_text(encoding="utf-8")).get("sha256")
        errors.extend(
            _validate_corpus_dir(
                med_files,
                inscription_schema,
                med_sha,
                vocab,
                known_reviewers,
                require_vocab_en=False,
            )
        )

    return errors


def _validate_corpus_dir(
    files: list[pathlib.Path],
    inscription_schema: Draft202012Validator,
    expected_sha: Any,
    vocab: dict[tuple[str, str], str],
    known_reviewers: set[str],
    *,
    require_vocab_en: bool,
) -> list[str]:
    errors: list[str] = []
    seen_ids: dict[str, pathlib.Path] = {}
    seen_signa: dict[str, pathlib.Path] = {}

    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path}: invalid JSON: {exc}")
            continue

        file_errors: list[str] = []
        check_schema(path, inscription_schema, data, file_errors)
        if file_errors:
            errors.extend(file_errors)
            continue

        rec_id = data["id"]
        if path.stem != rec_id:
            errors.append(f"{path}: filename stem '{path.stem}' does not match id '{rec_id}'")
        if rec_id in seen_ids:
            errors.append(f"{path}: duplicate id '{rec_id}' (also in {seen_ids[rec_id]})")
        seen_ids[rec_id] = path

        rundata_signum = data["rundata_signum"]
        if rundata_signum in seen_signa:
            errors.append(
                f"{path}: duplicate rundata_signum '{rundata_signum}' (also in {seen_signa[rundata_signum]})"
            )
        seen_signa[rundata_signum] = path

        if isinstance(expected_sha, str) and data["source"]["sha256"] != expected_sha:
            errors.append(
                f"{path}: source.sha256 '{data['source']['sha256']}' != config/source.json '{expected_sha}'"
            )

        obj = data["object"]
        for category, raw_key, sv_key, en_key in (
            ("object_type", "type", "object_type_sv", "object_type_en"),
            ("material_type", "material_type", "material_type_sv", "material_type_en"),
            ("material", "material", "material_sv", "material_en"),
        ):
            raw_val = obj[raw_key]
            sv_val = obj[sv_key]
            en_val = obj[en_key]
            if sv_val != raw_val:
                errors.append(f"{path}: object.{sv_key} ({sv_val!r}) != object.{raw_key} ({raw_val!r})")
            if raw_val is None:
                if en_val is not None:
                    errors.append(f"{path}: object.{en_key} must be null when object.{raw_key} is null")
            elif vocab:
                expected_en = vocab.get((category, raw_val))
                if expected_en is None:
                    if require_vocab_en or en_val is not None:
                        errors.append(
                            f"{path}: object.{raw_key} {raw_val!r} missing from data/vocabulary-sv-en.tsv ({category})"
                        )
                elif en_val != expected_en and (require_vocab_en or en_val is not None):
                    errors.append(
                        f"{path}: object.{en_key} ({en_val!r}) != vocabulary translation ({expected_en!r})"
                    )

        translit_bytes = data["inscription"]["transliteration"].encode("utf-8")
        section_labels = {s["label"] for s in data["inscription"]["sections"]}

        for tok in data["tokens"]:
            span = tok["span"]
            start, end = span["start"], span["end"]
            if start > end or end > len(translit_bytes):
                errors.append(
                    f"{path}: token[{tok['index']}]: invalid byte span {start}..{end} (len {len(translit_bytes)})"
                )
            else:
                try:
                    sliced = translit_bytes[start:end].decode("utf-8")
                except UnicodeDecodeError as exc:
                    errors.append(
                        f"{path}: token[{tok['index']}]: byte span {start}..{end} splits UTF-8: {exc}"
                    )
                else:
                    if sliced != tok["raw"]:
                        errors.append(
                            f"{path}: token[{tok['index']}]: span slice {sliced!r} != raw {tok['raw']!r}"
                        )

            if tok["section"] not in section_labels:
                errors.append(
                    f"{path}: token[{tok['index']}]: unknown section '{tok['section']}'"
                )

            for link_idx, link in enumerate(tok["links"]):
                if link["basis"] == "reviewed":
                    reviewer = link["by"]
                    if reviewer not in known_reviewers:
                        errors.append(
                            f"{path}: token[{tok['index']}].links[{link_idx}]: unknown reviewer '{reviewer}'"
                        )

    return errors


def main() -> int:
    errors = validate_repo(ROOT) + validate_photos(ROOT)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    count = len(list((ROOT / "inscriptions").glob("*.json")))
    viking_dir = ROOT / "inscriptions-viking"
    v_count = len(list(viking_dir.glob("*.json"))) if viking_dir.is_dir() else 0
    med_count = sum(len(list((ROOT / folder).glob("*.json"))) for folder, _ in MEDIEVAL_CORPORA)
    if v_count and med_count:
        print(
            f"Validated reviewers.yaml, config/source.json, photos/, {count} Proto-Norse, "
            f"{v_count} Viking Age, and {med_count} medieval inscription file(s)."
        )
    elif v_count:
        print(f"Validated reviewers.yaml, config/source.json, photos/, {count} Proto-Norse and {v_count} Viking Age inscription file(s).")
    else:
        print(f"Validated reviewers.yaml, config/source.json, photos/, and {count} inscription file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
