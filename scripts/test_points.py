# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/build_points.py, data/wikidata-places.csv, and schemas/points.schema.json."""

from __future__ import annotations

import hashlib
import math
import pathlib
import tempfile
import unittest

import build_points as bp

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def _record(
    rec_id: str,
    signum: str,
    country: str | None = "NO",
    *,
    rundata_signum: str | None = None,
    district: str | None = None,
    municipality: str | None = None,
    place: str | None = "Test",
    unknown_provenance: bool = False,
) -> dict[str, object]:
    return {
        "id": rec_id,
        "signum": signum,
        "rundata_signum": rundata_signum or signum,
        "object": {
            "find_place": {
                "place": place,
                "parish": None,
                "district": district,
                "municipality": municipality,
                "country": country,
                "unknown_provenance": unknown_provenance,
            }
        },
    }


class Rt90Tests(unittest.TestCase):
    def test_known_swedish_places(self) -> None:
        lat, lon = bp.rt90_to_wgs84(6580988.6, 1628231.7)
        self.assertLess(_haversine_m(lat, lon, 59.3302, 18.0581), 5.0)

        lat, lon = bp.rt90_to_wgs84(6178067.9, 1335827.8)
        self.assertLess(_haversine_m(lat, lon, 55.7040, 13.1936), 5.0)

        lat, lon = bp.rt90_to_wgs84(6393394.0, 1648668.1)
        self.assertLess(_haversine_m(lat, lon, 57.6410, 18.2948), 5.0)

    def test_parse_official_coordinate_formats(self) -> None:
        pt = bp.parse_official_coordinate("6611650.1630075")
        self.assertIsNotNone(pt)
        assert pt is not None
        self.assertTrue(59.5 < pt[0] < 59.7)
        self.assertTrue(18.0 < pt[1] < 18.2)

        self.assertEqual(bp.parse_official_coordinate("(55.7041 ; 13.1936)"), (55.7041, 13.1936))
        self.assertEqual(bp.parse_official_coordinate("HY 30 (60.3970 ; 5.3230)"), (60.3970, 5.3230))
        self.assertEqual(bp.parse_official_coordinate("(60,3970 ; 5,3230)"), (60.3970, 5.3230))

        self.assertIsNone(bp.parse_official_coordinate(""))
        self.assertIsNone(bp.parse_official_coordinate("   "))
        self.assertIsNone(bp.parse_official_coordinate("(0 ; 0)"))
        self.assertIsNone(bp.parse_official_coordinate("(95.0 ; 10.0)"))
        self.assertIsNone(bp.parse_official_coordinate("not a coordinate"))


class ValidationTests(unittest.TestCase):
    def test_accepts_valid_countries(self) -> None:
        cases = [
            (_record("n-1", "N 1", "NO", district="Hordaland fylke"), 60.3975, 5.32333),
            (_record("gr-10", "GR 10", "GL"), 59.99375, -44.723),
            (_record("is-1", "IS 1", "IS"), 64.7667, -21.65),
            (_record("dr-4", "DR 4", "DE", district="Sydslesvig"), 54.51528, 9.56972),
            (_record("dr-224", "DR 224", "DK", district="Bårse hd, Sjælland"), 55.1261, 11.95),
            (_record("dr-mnor2002-11b", "DR MNOR2002;11B", None, place="Fyndplats: Daugmale"), 56.83139, 24.38167),
        ]
        for rec, lat, lon in cases:
            self.assertIsNone(bp.validate_point_in_region(rec, lat, lon), rec["id"])

    def test_rejects_wrong_country_and_fylke(self) -> None:
        self.assertIsNotNone(bp.validate_point_in_region(_record("n-bad", "N 999", "NO"), 50.0, 10.0))
        self.assertIsNotNone(bp.validate_point_in_region(_record("n-zero", "N 998", "NO"), 0.0, 0.0))
        self.assertIsNotNone(
            bp.validate_point_in_region(
                _record("n-435", "N 435", "NO", district="Møre og Romsdal fylke"),
                61.0467,
                7.81245,
            )
        )


class BuildTests(unittest.TestCase):
    def test_precedence_coins_rounding_and_schema(self) -> None:
        records = {
            "n-kj91": _record("n-kj91", "N KJ91", "NO"),
            "u-1": _record("u-1", "U 1", "SE"),
            "n-288": _record("n-288", "N 288", "NO", rundata_signum="N 288 M"),
            "dr-m1": _record("dr-m1", "DR M1", "DK", place=None),
            "unk-1": _record("unk-1", "N 999", "NO", place=None, unknown_provenance=True),
            "u-2": _record("u-2", "U 2", "SE"),
        }
        official = {
            "N KJ91": (61.0, 6.0),
            "U 1": (59.330219, 18.058114),
        }
        wikidata = {
            "N KJ91": (60.3975, 5.32333, "Q153430"),
            "U 1": (59.34, 18.06, "Q1754"),
            "N 288": (60.397504, 5.323334, "Q153430"),
            "DR M1": (55.6761, 12.5683, "Q1748"),
        }
        doc, report = bp.build_points_data(
            records,
            official,
            wikidata,
            version="2026.12.29-1",
            srd_sha256="a" * 64,
            wikidata_sha256="c" * 64,
            placed={"N KJ91": (60.3016, 6.1691)},
        )
        self.assertEqual(bp.validate_points_document(doc, REPO_ROOT), [])
        self.assertEqual(doc["points"]["n-kj91"], [60.3016, 6.1691, 2])
        self.assertEqual(doc["points"]["u-1"], [59.33022, 18.05811, 0])
        self.assertEqual(doc["points"]["n-288"], [60.3975, 5.32333, 3])
        self.assertNotIn("dr-m1", doc["points"])
        self.assertNotIn("unk-1", doc["points"])
        self.assertNotIn("u-2", doc["points"])
        self.assertEqual(list(doc["points"].keys()), sorted(doc["points"].keys()))
        self.assertEqual(report["placed"], 1)
        self.assertEqual(report["official"], 1)
        self.assertEqual(report["wikidata"], 1)
        self.assertEqual(report["unplaced_coin_or_unknown"], 2)
        self.assertEqual(report["missing_count"], 3)

        with tempfile.TemporaryDirectory() as tmp:
            out_path, digest, size = bp.write_points_output(doc, pathlib.Path(tmp))
            raw = out_path.read_bytes()
            self.assertEqual(len(raw), size)
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
            sha_text = (pathlib.Path(tmp) / "points.json.sha256").read_text(encoding="utf-8")
            self.assertEqual(sha_text, f"{digest}  points.json\n")

    def test_all_placed_and_wikidata_signa_are_valid(self) -> None:
        records = bp.load_corpus_records(REPO_ROOT)
        by_signum: dict[str, dict[str, object]] = {}
        by_bare: dict[str, dict[str, object]] = {}
        for rec in records.values():
            sig = " ".join(str(rec["signum"]).split())
            bsig = bp.bare_signum(str(rec["rundata_signum"]))
            by_signum[sig] = rec
            by_bare[bsig] = rec

        for sig in bp.PLACED:
            self.assertTrue(sig in by_signum or sig in by_bare, f"PLACED signum missing: {sig}")

        csv_path = REPO_ROOT / "data" / "wikidata-places.csv"
        wd_map, wd_rows = bp.read_wikidata_places(csv_path)
        self.assertEqual(len(wd_rows), 359)
        self.assertEqual(len(wd_map), 1274)
        for sig, (lat, lon, qid) in wd_map.items():
            rec = by_signum.get(sig) or by_bare.get(sig)
            self.assertIsNotNone(rec, f"Wikidata signum missing in corpus: {sig} ({qid})")
            assert rec is not None
            self.assertFalse(bp.is_unplaced_coin_or_unknown(rec), f"Unplaced coin in Wikidata table: {sig}")
            self.assertIsNone(bp.validate_point_in_region(rec, lat, lon), f"{sig} ({qid})")

    def test_wikidata_rows_do_not_mix_districts_or_countries(self) -> None:
        records = bp.load_corpus_records(REPO_ROOT)
        by_signum: dict[str, dict[str, object]] = {}
        by_bare: dict[str, dict[str, object]] = {}
        for rec in records.values():
            sig = " ".join(str(rec["signum"]).split())
            bsig = bp.bare_signum(str(rec["rundata_signum"]))
            by_signum[sig] = rec
            by_bare[bsig] = rec

        csv_path = REPO_ROOT / "data" / "wikidata-places.csv"
        _, wd_rows = bp.read_wikidata_places(csv_path)
        seen_qids: set[str] = set()
        for row in wd_rows:
            qid = row["wikidata_id"]
            self.assertNotIn(qid, seen_qids, f"Duplicate Wikidata QID: {qid}")
            seen_qids.add(qid)
            countries: set[str] = set()
            districts: set[str] = set()
            for raw_sig in row["signums"]:  # type: ignore[union-attr]
                sig = " ".join(str(raw_sig).split())
                if not sig:
                    continue
                rec = by_signum.get(sig) or by_bare.get(sig)
                self.assertIsNotNone(rec, f"Missing signum {sig} in {qid}")
                assert rec is not None
                fp = dict(dict(rec["object"])["find_place"])  # type: ignore[arg-type]
                country = str(fp.get("country") or "").strip()
                district = str(fp.get("district") or "").strip()
                if country:
                    countries.add(country)
                if district:
                    districts.add(district.split(",")[0].strip())
            self.assertLessEqual(
                len(countries),
                1,
                f"Row {qid} ({row['place']}) mixes countries: {sorted(countries)}",
            )
            self.assertLessEqual(
                len(districts),
                1,
                f"Row {qid} ({row['place']}) mixes districts: {sorted(districts)}",
            )


if __name__ == "__main__":
    unittest.main()
