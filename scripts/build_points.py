#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Build points.json: find-place coordinates for the Scandinavian inscriptions corpus.

Reads official find-place coordinates from the pinned Rundata 3.1 archive
(`srd2014.zip`, `RUNDATA.xls`, column "Koordinater"; never "Nuv. koord."),
overrides ten records with village or parish placements, and supplements the
largest missing sites from verified Wikidata (CC0) entries in
`data/wikidata-places.csv`.

Origin codes in `points.json`:
  0 = official Rundata archive (`srd2014.zip`)
  2 = placed by hand (village or parish)
  3 = placed by town or site (Wikidata, CC0)

Nothing is imported from rundata-net or any third-party copy of Rundata.
Coins (`DR M...`) without a find place in Rundata receive no point.
Every Wikidata point is checked against the find's country and, where known,
its province or district.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import pathlib
import re
import sys
import zipfile
from typing import Any

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
FORMAT_VERSION = 1
LICENCE = "ODbL-1.0 AND DbCL-1.0"
VERSION_RE = re.compile(r"^\d{4}\.\d{2}\.\d{2}-\d+$")
QID_RE = re.compile(r"^Q[1-9]\d*$")
ORIGIN_OFFICIAL = 0
ORIGIN_PLACED = 2
ORIGIN_WIKIDATA = 3

CORPUS_DIRS = (
    "inscriptions",
    "inscriptions-viking",
    "inscriptions-medieval",
    "inscriptions-gotland",
)

# Ten village or parish placements (origin 2), overriding all other sources.
PLACED: dict[str, tuple[float, float]] = {
    "N KJ91": (60.3016, 6.1691),     # Torvikbygd, Jondal
    "N KJ78": (58.3454, 6.2946),     # Sokndal
    "N KJ40": (59.7783, 5.2347),     # island of Bomlo
    "N KJ29B": (58.6655, 5.6379),    # Naerbo
    "N KJ39": (60.3920, 10.5118),    # Tingelstad
    "N KJ50": (63.6329, 8.7066),     # Dolm, Hitra
    "DR IK78": (55.8467, 12.1761),   # Slangerup
    "DR IK340": (54.9667, 11.5500),  # Femo
    "DR IK135": (56.3874, 10.0845),  # Olst
    "DR IK166": (55.2430, 9.2630),   # Skrydstrup, 3 km west of Vojens
}

RT90_RE = re.compile(r"^\s*(\d{7}(?:,\d+)?)\s*\.\s*(\d{7}(?:,\d+)?)\s*$")
WGS84_RE = re.compile(r"\(\s*(-?\d+(?:[.,]\d+)?)\s*;\s*(-?\d+(?:[.,]\d+)?)\s*\)")
TRAILING_FLAGS_RE = re.compile(r"(\s+[U$†MV~°#]+)+$")

# Generous bounding boxes (lat_min, lat_max, lon_min, lon_max) for countries.
COUNTRY_BOX: dict[str, tuple[float, float, float, float]] = {
    "NO": (57.9, 71.3, 4.4, 31.3),
    "SE": (55.2, 69.2, 10.9, 24.3),
    "DK": (54.4, 57.9, 8.0, 15.3),
    "DE": (47.2, 55.1, 5.8, 15.1),
    "GB": (49.8, 60.9, -8.7, 1.9),
    "IE": (51.3, 55.5, -10.7, -5.9),
    "IM": (54.0, 54.5, -4.9, -4.2),
    "IS": (63.2, 66.7, -24.6, -13.3),
    "FO": (61.3, 62.5, -7.8, -6.1),
    "GL": (59.7, 83.7, -73.5, -11.5),
    "FR": (41.3, 51.2, -5.2, 9.6),
    "FI": (59.7, 70.2, 19.0, 31.7),
    "IT": (36.6, 47.2, 6.5, 18.6),
    "LV": (55.6, 58.2, 20.9, 28.3),
    "NL": (50.7, 53.7, 3.3, 7.3),
    "PL": (49.0, 54.9, 14.0, 24.2),
    "RU": (50.0, 70.5, 27.0, 60.0),
    "UA": (44.3, 52.4, 22.1, 40.3),
    "TR": (35.8, 42.2, 25.9, 44.9),
}

# Fallback boxes when a record has no country code (e.g. DR without district).
PREFIX_BOX: dict[str, tuple[float, float, float, float]] = {
    "DR": (54.4, 57.9, 8.0, 15.3),
    "N": (57.9, 71.3, 4.4, 31.3),
    "G": (56.8, 58.0, 17.9, 19.4),
    "GR": (59.7, 83.7, -73.5, -11.5),
    "IS": (63.2, 66.7, -24.6, -13.3),
    "FR": (61.3, 62.5, -7.8, -6.1),
    "IM": (54.0, 54.5, -4.9, -4.2),
    "IR": (51.3, 55.5, -10.7, -5.9),
    "E": (49.8, 56.0, -6.5, 1.9),
    "Sc": (54.6, 61.0, -8.7, -0.5),
    "Or": (58.7, 59.5, -3.5, -2.3),
    "Sh": (59.8, 60.9, -2.2, -0.7),
    "SE": (55.2, 69.2, 10.9, 24.3),
    "DE": (47.2, 55.1, 5.8, 15.1),
    "NL": (50.7, 53.7, 3.3, 7.3),
    "RU": (50.0, 70.5, 27.0, 60.0),
    "PL": (49.0, 54.9, 14.0, 24.2),
    "UA": (44.3, 52.4, 22.1, 40.3),
    "By": (35.8, 42.2, 25.9, 44.9),
}

# Generous bounding boxes for traditional Norwegian counties (fylker).
NO_FYLKE_BOX: dict[str, tuple[float, float, float, float]] = {
    "østfold": (58.85, 59.85, 10.5, 11.95),
    "akershus": (59.5, 60.65, 10.25, 11.95),
    "oslo": (59.8, 60.15, 10.45, 11.0),
    "hedmark": (59.85, 62.7, 10.2, 12.9),
    "oppland": (60.1, 62.4, 7.2, 11.1),
    "buskerud": (59.45, 61.15, 7.4, 10.65),
    "vestfold": (58.9, 59.8, 9.75, 10.65),
    "telemark": (58.7, 60.2, 7.2, 10.0),
    "aust-agder": (58.1, 59.70, 6.8, 9.3),
    "vest-agder": (57.95, 59.2, 6.2, 8.2),
    "rogaland": (58.25, 59.85, 4.85, 7.25),
    "hordaland": (59.45, 61.0, 4.7, 7.75),
    "sogn og fjordane": (60.8, 62.4, 4.6, 8.4),
    "møre og romsdal": (61.9, 63.6, 5.4, 9.6),
    "sør-trøndelag": (62.2, 64.45, 8.2, 12.2),
    "nord-trøndelag": (63.2, 65.2, 10.1, 14.3),
    "nordland": (64.9, 69.4, 11.5, 18.2),
    "troms": (68.3, 70.4, 15.8, 22.9),
    "finnmark": (68.5, 71.25, 21.3, 31.2),
}

# Bounding boxes for historical Danish regions (includes Skane/Blekinge/Halland and Sydslesvig).
DR_DISTRICT_BOX: dict[str, tuple[float, float, float, float]] = {
    "skåne": (55.3, 56.6, 12.4, 14.6),
    "blekinge": (55.9, 56.6, 14.4, 16.0),
    "halland": (56.3, 57.7, 11.8, 13.5),
    "sydslesvig": (54.3, 55.0, 8.3, 10.1),
    "bornholm": (54.9, 55.4, 14.6, 15.2),
    "fyn": (54.8, 55.7, 9.7, 10.95),
    "lolland": (54.6, 55.0, 10.9, 12.0),
    "falster": (54.5, 55.0, 11.7, 12.2),
    "sjælland": (54.95, 56.2, 10.9, 12.7),
    "nørrejylland": (55.3, 57.8, 8.0, 11.2),
    "sønderjylland": (54.7, 55.5, 8.3, 10.1),
}


def bare_signum(sig: str) -> str:
    """Strip trailing Rundata period/status flags such as U, $, †, M, V, ~, °, #."""
    return TRAILING_FLAGS_RE.sub("", " ".join(sig.split()))


def rt90_to_wgs84(northing: float, easting: float) -> tuple[float, float]:
    """Convert RT90 2.5 gon V (EPSG:3021) northing/easting to WGS 84 (lat, lon).

    Uses Lantmateriet's Gauss-Kruger inverse series on GRS80/WGS84 with the
    published RT90 2.5 gon V projection parameters (pure stdlib math).
    """
    a = 6378137.0
    f = 1.0 / 298.257222101
    e2 = f * (2.0 - f)
    n = f / (2.0 - f)
    a_hat = a / (1.0 + n) * (1.0 + n**2 / 4.0 + n**4 / 64.0)
    lam0 = math.radians(15.0 + 48.0 / 60.0 + 22.624306 / 3600.0)
    k0 = 1.00000561024
    false_northing = -667.711
    false_easting = 1500064.274

    delta1 = n / 2.0 - (2.0 / 3.0) * n**2 + (37.0 / 96.0) * n**3 - n**4 / 360.0
    delta2 = n**2 / 48.0 + n**3 / 15.0 - (437.0 / 1440.0) * n**4
    delta3 = (17.0 / 480.0) * n**3 - (37.0 / 840.0) * n**4
    delta4 = (4397.0 / 161280.0) * n**4

    a_star = e2 + e2**2 + e2**3 + e2**4
    b_star = -(7.0 * e2**2 + 17.0 * e2**3 + 30.0 * e2**4) / 6.0
    c_star = (224.0 * e2**3 + 889.0 * e2**4) / 120.0
    d_star = -(4279.0 * e2**4) / 1260.0

    xi = (northing - false_northing) / (k0 * a_hat)
    eta = (easting - false_easting) / (k0 * a_hat)

    xi_p = xi - (
        delta1 * math.sin(2.0 * xi) * math.cosh(2.0 * eta)
        + delta2 * math.sin(4.0 * xi) * math.cosh(4.0 * eta)
        + delta3 * math.sin(6.0 * xi) * math.cosh(6.0 * eta)
        + delta4 * math.sin(8.0 * xi) * math.cosh(8.0 * eta)
    )
    eta_p = eta - (
        delta1 * math.cos(2.0 * xi) * math.sinh(2.0 * eta)
        + delta2 * math.cos(4.0 * xi) * math.sinh(4.0 * eta)
        + delta3 * math.cos(6.0 * xi) * math.sinh(6.0 * eta)
        + delta4 * math.cos(8.0 * xi) * math.sinh(8.0 * eta)
    )

    phi_star = math.asin(math.sin(xi_p) / math.cosh(eta_p))
    lon = lam0 + math.atan(math.sinh(eta_p) / math.cos(xi_p))
    sin_phi = math.sin(phi_star)
    lat = phi_star + sin_phi * math.cos(phi_star) * (
        a_star
        + b_star * sin_phi**2
        + c_star * sin_phi**4
        + d_star * sin_phi**6
    )
    return math.degrees(lat), math.degrees(lon)


def parse_official_coordinate(raw: str) -> tuple[float, float] | None:
    """Parse a value from Rundata's "Koordinater" column into WGS 84 (lat, lon).

    Handles Swedish RT90 2.5 gon V (`northing.easting`) and WGS 84 `(lat ; lon)`
    with optional leading map sheet codes such as `HY 30 (...)`.
    """
    text = raw.strip()
    if not text:
        return None
    match = RT90_RE.match(text)
    if match:
        northing = float(match.group(1).replace(",", "."))
        easting = float(match.group(2).replace(",", "."))
        lat, lon = rt90_to_wgs84(northing, easting)
        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
            return lat, lon
        return None
    match = WGS84_RE.search(text)
    if match:
        lat = float(match.group(1).replace(",", "."))
        lon = float(match.group(2).replace(",", "."))
        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0 and (lat != 0.0 or lon != 0.0):
            return lat, lon
    return None


def _in_box(lat: float, lon: float, box: tuple[float, float, float, float]) -> bool:
    lat_min, lat_max, lon_min, lon_max = box
    return lat_min <= lat <= lat_max and lon_min <= lon <= lon_max


def is_unplaced_coin_or_unknown(record: dict[str, Any]) -> bool:
    """Return True for finds that must not receive a point."""
    find_place = record["object"]["find_place"]
    if find_place.get("unknown_provenance"):
        return True
    place = (find_place.get("place") or "").strip()
    if record["signum"].startswith("DR M") and not place:
        return True
    return False


def validate_point_in_region(
    record: dict[str, Any],
    lat: float,
    lon: float,
) -> str | None:
    """Return a rejection reason if a point does not fit the record's country or district."""
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0) or (lat == 0.0 and lon == 0.0):
        return "invalid or zero coordinates"

    find_place = record["object"]["find_place"]
    country = find_place.get("country")
    prefix = record["signum"].split()[0]
    district = (find_place.get("district") or "").lower()

    if country in COUNTRY_BOX:
        if not _in_box(lat, lon, COUNTRY_BOX[country]):
            return f"outside country {country} ({lat:.5f}, {lon:.5f})"
    elif prefix in PREFIX_BOX:
        # Coin finds with explicit foreign find places (e.g. Daugmale, Latvia) may not match DR prefix.
        if not (record["signum"].startswith("DR M") and (find_place.get("place") or "").strip()):
            if not _in_box(lat, lon, PREFIX_BOX[prefix]):
                return f"outside expected region for prefix {prefix} ({lat:.5f}, {lon:.5f})"

    if country == "NO" or prefix == "N":
        for fylke, box in NO_FYLKE_BOX.items():
            if fylke in district:
                if not _in_box(lat, lon, box):
                    return f"outside Norwegian county {fylke} ({lat:.5f}, {lon:.5f})"
                break

    if prefix == "DR" and district:
        # Rundata lists Nyborg/Slipshavn (Fyn) under "Vindinge hd, Norrejylland".
        is_fyn_slipshavn = (find_place.get("municipality") or "").lower() == "nyborg"
        if not is_fyn_slipshavn:
            for region, box in DR_DISTRICT_BOX.items():
                if region in district:
                    if not _in_box(lat, lon, box):
                        return f"outside Danish region {region} ({lat:.5f}, {lon:.5f})"
                    break

    return None


def round_point(lat: float, lon: float, origin: int) -> list[float | int]:
    """Format a point as [lat, lon, origin] rounded to five decimal places."""
    return [round(lat, 5), round(lon, 5), origin]


def load_corpus_records(root: pathlib.Path) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    for folder in CORPUS_DIRS:
        corpus_dir = root / folder
        if not corpus_dir.is_dir():
            continue
        for path in sorted(corpus_dir.glob("*.json")):
            rec = json.loads(path.read_text(encoding="utf-8"))
            records[rec["id"]] = rec
    return records


def read_official_coordinates(archive_bytes: bytes) -> dict[str, tuple[float, float]]:
    """Read official find-place coordinates from srd2014.zip RUNDATA.xls.

    Only reads "Koordinater" (original find place). Never reads "Nuv. koord.".
    Returns a map keyed by exact normalized signum and bare signum fallbacks.
    """
    import xlrd  # lazy import so CI runs tests without xlrd

    exact: dict[str, str] = {}
    bare_map: dict[str, list[str]] = collections.defaultdict(list)
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as zf:
        wb = xlrd.open_workbook(file_contents=zf.read("RUNDATA.xls"))
        sh = wb.sheet_by_index(0)
        headers = [str(sh.cell_value(0, c)).strip() for c in range(sh.ncols)]
        col = {h: i for i, h in enumerate(headers)}
        sig_col = col["Signum"]
        coord_col = col["Koordinater"]
        for row_idx in range(1, sh.nrows):
            sig = " ".join(str(sh.cell_value(row_idx, sig_col)).split())
            raw = str(sh.cell_value(row_idx, coord_col)).strip()
            if not sig or not raw:
                continue
            exact[sig] = raw
            bare_map[bare_signum(sig)].append(raw)

    parsed: dict[str, tuple[float, float]] = {}
    for sig, raw in exact.items():
        pt = parse_official_coordinate(raw)
        if pt is not None:
            parsed[sig] = pt
    for bsig, raws in bare_map.items():
        if bsig in parsed:
            continue
        for raw in raws:
            pt = parse_official_coordinate(raw)
            if pt is not None:
                parsed[bsig] = pt
                break
    return parsed


def read_wikidata_places(
    csv_path: pathlib.Path,
) -> tuple[dict[str, tuple[float, float, str]], list[dict[str, Any]]]:
    """Read verified Wikidata town or site coordinates from data/wikidata-places.csv.

    Expected columns: place, wikidata_id, lat, lon, signums (pipe-separated).
    """
    by_signum: dict[str, tuple[float, float, str]] = {}
    rows: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        expected = ["place", "wikidata_id", "lat", "lon", "signums"]
        if reader.fieldnames != expected:
            raise ValueError(f"Expected CSV columns {expected}, got {reader.fieldnames}")
        for line_no, raw in enumerate(reader, start=2):
            place = (raw["place"] or "").strip()
            qid = (raw["wikidata_id"] or "").strip()
            if not place:
                raise ValueError(f"{csv_path}:{line_no}: empty place")
            if not QID_RE.match(qid):
                raise ValueError(f"{csv_path}:{line_no}: invalid Wikidata id {qid!r}")
            lat = float(raw["lat"])
            lon = float(raw["lon"])
            if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0) or (lat == 0.0 and lon == 0.0):
                raise ValueError(f"{csv_path}:{line_no}: out-of-range coordinates ({lat}, {lon})")
            signums = [" ".join(s.split()) for s in raw["signums"].split("|") if s.strip()]
            if not signums:
                raise ValueError(f"{csv_path}:{line_no}: empty signums list")
            for sig in signums:
                if sig in by_signum:
                    raise ValueError(f"{csv_path}:{line_no}: duplicate signum {sig!r}")
                by_signum[sig] = (lat, lon, qid)
            rows.append(
                {
                    "place": place,
                    "wikidata_id": qid,
                    "lat": lat,
                    "lon": lon,
                    "signums": signums,
                }
            )
    return by_signum, rows


def lookup_coord(
    record: dict[str, Any],
    exact: dict[str, tuple[float, float]],
) -> tuple[float, float] | None:
    rsig = " ".join(record["rundata_signum"].split())
    if rsig in exact:
        return exact[rsig]
    bsig = bare_signum(rsig)
    if bsig in exact:
        return exact[bsig]
    return None


def build_points_data(
    records: dict[str, dict[str, Any]],
    official_exact: dict[str, tuple[float, float]],
    wikidata_by_signum: dict[str, tuple[float, float, str]],
    *,
    version: str,
    srd_sha256: str,
    wikidata_sha256: str,
    placed: dict[str, tuple[float, float]] = PLACED,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Combine coordinate sources into a validated points document and report dict.

    Precedence: placed by hand (2) > official Rundata (0) > Wikidata (3).
    """
    if not VERSION_RE.match(version):
        raise ValueError(f"version must match YYYY.MM.DD-N, got {version!r}")

    points: dict[str, list[float | int]] = {}
    counts: collections.Counter[str] = collections.Counter()
    missing: list[str] = []

    for rec_id in sorted(records):
        record = records[rec_id]
        signum = " ".join(record["signum"].split())
        bsig = bare_signum(record["rundata_signum"])

        if is_unplaced_coin_or_unknown(record):
            counts["unplaced_coin_or_unknown"] += 1
            missing.append(rec_id)
            continue

        placed_pt = placed.get(signum) or placed.get(bsig)
        if placed_pt is not None:
            points[rec_id] = round_point(placed_pt[0], placed_pt[1], ORIGIN_PLACED)
            counts["placed"] += 1
            continue

        official_pt = lookup_coord(record, official_exact)
        if official_pt is not None:
            points[rec_id] = round_point(official_pt[0], official_pt[1], ORIGIN_OFFICIAL)
            counts["official"] += 1
            continue

        wd_entry = wikidata_by_signum.get(signum) or wikidata_by_signum.get(bsig)
        if wd_entry is not None:
            lat, lon, qid = wd_entry
            reason = validate_point_in_region(record, lat, lon)
            if reason is not None:
                raise ValueError(f"Wikidata point {qid} for {signum} ({rec_id}) failed check: {reason}")
            points[rec_id] = round_point(lat, lon, ORIGIN_WIKIDATA)
            counts["wikidata"] += 1
            continue

        missing.append(rec_id)
        counts["missing"] += 1

    sources: list[dict[str, Any]] = [
        {
            "origin": ORIGIN_OFFICIAL,
            "name": "Samnordisk runtextdatabas (Scandinavian Runic-text Database), Uppsala University",
            "url": "https://www.uu.se/institution/nordiska-sprak/forskning/projekt/samnordisk-runtextdatabas",
            "licence": "ODbL-1.0 AND DbCL-1.0",
            "archive": "srd2014.zip",
            "sha256": srd_sha256,
            "note": "Column Koordinater (original find place). RT90 2.5 gon V converted to WGS 84. Nuv. koord. is never used.",
        },
        {
            "origin": ORIGIN_PLACED,
            "name": "Wurda village or parish placements",
            "url": "https://github.com/wurdanet/wurda-inscriptions",
            "licence": "ODbL-1.0 AND DbCL-1.0",
            "note": "Ten approximate village or parish positions used where source coordinates are missing or lie far from the named parish.",
        },
        {
            "origin": ORIGIN_WIKIDATA,
            "name": "Wikidata",
            "url": "https://www.wikidata.org/",
            "licence": "CC0-1.0",
            "sha256": wikidata_sha256,
            "note": "Town or site coordinates from Wikidata (CC0) listed in data/wikidata-places.csv. Shows the town or site, not the exact find spot.",
        },
    ]

    document = {
        "format_version": FORMAT_VERSION,
        "version": version,
        "licence": LICENCE,
        "sources": sources,
        "points": points,
    }
    report = {
        "version": version,
        "total_records": len(records),
        "total_points": len(points),
        "official": counts["official"],
        "placed": counts["placed"],
        "wikidata": counts["wikidata"],
        "unplaced_coin_or_unknown": counts["unplaced_coin_or_unknown"],
        "missing_count": counts["missing"] + counts["unplaced_coin_or_unknown"],
    }
    return document, report


def validate_points_document(document: dict[str, Any], root: pathlib.Path = ROOT) -> list[str]:
    schema = json.loads((root / "schemas" / "points.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    return [
        f"{'.'.join(str(p) for p in err.path) or '<root>'}: {err.message}"
        for err in sorted(validator.iter_errors(document), key=lambda e: list(e.path))
    ]


def write_points_output(document: dict[str, Any], out_dir: pathlib.Path) -> tuple[pathlib.Path, str, int]:
    """Write compact deterministic points.json and points.json.sha256."""
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n"
    data = payload.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()

    points_path = out_dir / "points.json"
    sha_path = out_dir / "points.json.sha256"
    points_path.write_bytes(data)
    sha_path.write_text(f"{digest}  points.json\n", encoding="utf-8")
    return points_path, digest, len(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=pathlib.Path, help="Path to srd2014.zip")
    parser.add_argument("--version", required=True, help="Points release version (YYYY.MM.DD-N)")
    parser.add_argument("--out", required=True, type=pathlib.Path, help="Output directory")
    parser.add_argument("--root", type=pathlib.Path, default=ROOT, help="Repository root")
    parser.add_argument(
        "--wikidata-csv",
        type=pathlib.Path,
        help="Path to wikidata-places.csv (defaults to <root>/data/wikidata-places.csv)",
    )
    parser.add_argument("--report", type=pathlib.Path, help="Optional JSON report path")
    args = parser.parse_args(argv)

    source_cfg = json.loads((args.root / "config" / "source.json").read_text(encoding="utf-8"))
    expected_sha = source_cfg["sha256"]
    archive_bytes = args.archive.read_bytes()
    actual_sha = hashlib.sha256(archive_bytes).hexdigest()
    if actual_sha != expected_sha:
        raise ValueError(f"srd2014.zip SHA-256 mismatch: got {actual_sha}, expected {expected_sha}")

    wikidata_csv = args.wikidata_csv or (args.root / "data" / "wikidata-places.csv")
    wikidata_sha = hashlib.sha256(wikidata_csv.read_bytes()).hexdigest()

    records = load_corpus_records(args.root)
    official_exact = read_official_coordinates(archive_bytes)
    wikidata_by_signum, _ = read_wikidata_places(wikidata_csv)

    document, report = build_points_data(
        records,
        official_exact,
        wikidata_by_signum,
        version=args.version,
        srd_sha256=actual_sha,
        wikidata_sha256=wikidata_sha,
    )

    errors = validate_points_document(document, args.root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    points_path, digest, size = write_points_output(document, args.out)
    report["bytes"] = size
    report["sha256"] = digest
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "output": str(points_path),
                "bytes": size,
                "sha256": digest,
                "total_records": report["total_records"],
                "total_points": report["total_points"],
                "official": report["official"],
                "placed": report["placed"],
                "wikidata": report["wikidata"],
                "unplaced_coin_or_unknown": report["unplaced_coin_or_unknown"],
                "missing_count": report["missing_count"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
