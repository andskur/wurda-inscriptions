# SPDX-License-Identifier: MPL-2.0
"""Unit tests for scripts/build_points.py and schemas/points.schema.json."""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import sqlite3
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
            }
        },
    }


class Rt90Tests(unittest.TestCase):
    def test_known_swedish_places(self) -> None:
        # Stockholm central station (EPSG:3021 -> WGS 84)
        lat, lon = bp.rt90_to_wgs84(6580988.6, 1628231.7)
        self.assertLess(_haversine_m(lat, lon, 59.3302, 18.0581), 5.0)

        # Lund cathedral (EPSG:3021 -> WGS 84)
        lat, lon = bp.rt90_to_wgs84(6178067.9, 1335827.8)
        self.assertLess(_haversine_m(lat, lon, 55.7040, 13.1936), 5.0)

        # Visby on Gotland (EPSG:3021 -> WGS 84)
        lat, lon = bp.rt90_to_wgs84(6393394.0, 1648668.1)
        self.assertLess(_haversine_m(lat, lon, 57.6410, 18.2948), 5.0)

    def test_parse_official_coordinate_formats(self) -> None:
        # RT90 northing.easting
        pt = bp.parse_official_coordinate("6611650.1630075")
        self.assertIsNotNone(pt)
        assert pt is not None
        self.assertTrue(59.5 < pt[0] < 59.7)
        self.assertTrue(18.0 < pt[1] < 18.2)

        # WGS 84 (lat ; lon) with optional map sheet prefix
        self.assertEqual(bp.parse_official_coordinate("(55.7041 ; 13.1936)"), (55.7041, 13.1936))
        self.assertEqual(bp.parse_official_coordinate("HY 30 (60.3970 ; 5.3230)"), (60.3970, 5.3230))
        self.assertEqual(bp.parse_official_coordinate("(60,3970 ; 5,3230)"), (60.3970, 5.3230))

        # Blank or invalid
        self.assertIsNone(bp.parse_official_coordinate(""))
        self.assertIsNone(bp.parse_official_coordinate("   "))
        self.assertIsNone(bp.parse_official_coordinate("(0 ; 0)"))
        self.assertIsNone(bp.parse_official_coordinate("(95.0 ; 10.0)"))
        self.assertIsNone(bp.parse_official_coordinate("not a coordinate"))


class ValidationTests(unittest.TestCase):
    def test_accepts_valid_countries(self) -> None:
        cases = [
            (_record("n-1", "N 1", "NO", district="Hordaland fylke"), 60.397, 5.323),
            (_record("gr-90", "GR 90", "GL"), 74.3333, -56.6833),
            (_record("is-1", "IS 1", "IS"), 64.1466, -21.9426),
            (_record("fr-1", "FR 1", "FO"), 61.952, -6.793),
            (_record("dr-1", "DR 1", "DE", district="Sydslesvig"), 54.486, 9.565),
            (_record("dr-221", "DR 221", "DK", district="Bårse hd, Sjælland"), 55.0064, 11.906),
            (_record("dr-ik394", "DR IK394", "DK", district="Vindinge hd, Nørrejylland", municipality="Nyborg"), 55.2869, 10.8258),
            (_record("n-190", "N 190", "NO", district="Aust-Agder fylke"), 59.6548, 7.16374),
        ]
        for rec, lat, lon in cases:
            self.assertIsNone(bp.validate_rundata_net_point(rec, lat, lon), rec["id"])

    def test_rejects_wrong_country_fylke_and_known_bad(self) -> None:
        self.assertIsNotNone(bp.validate_rundata_net_point(_record("n-bad", "N 999", "NO"), 50.0, 10.0))
        self.assertIsNotNone(bp.validate_rundata_net_point(_record("n-zero", "N 998", "NO"), 0.0, 0.0))
        self.assertIsNotNone(
            bp.validate_rundata_net_point(
                _record("n-435", "N 435", "NO", district="Møre og Romsdal fylke"),
                61.0467,
                7.81245,
            )
        )
        self.assertIsNotNone(
            bp.validate_rundata_net_point(
                _record("n-a368", "N A368", "NO", district="Hedmark fylke"),
                61.1305,
                8.59075,
            )
        )
        self.assertIsNotNone(
            bp.validate_rundata_net_point(
                _record("dr-111", "DR 111", "DK", district="Skast hd, Nørrejylland", municipality="Esbjerg"),
                56.4594,
                10.4303,
            )
        )
        self.assertIsNotNone(
            bp.validate_rundata_net_point(
                _record("ru-melnikova2001-196", "RU Melnikova2001;196", "RU"),
                57.9834,
                30.0298,
            )
        )
        self.assertIsNotNone(
            bp.validate_rundata_net_point(
                _record("n-61", "N 61", "NO", district="Oppland fylke"),
                61.8149,
                8.50833,
            )
        )


class BuildTests(unittest.TestCase):
    def test_precedence_rounding_and_schema(self) -> None:
        records = {
            "n-kj91": _record("n-kj91", "N KJ91", "NO"),
            "u-1": _record("u-1", "U 1", "SE"),
            "n-1": _record("n-1", "N 1", "NO", rundata_signum="N 1 M"),
            "n-435": _record("n-435", "N 435", "NO", district="Møre og Romsdal fylke"),
            "u-2": _record("u-2", "U 2", "SE"),
        }
        official = {
            "N KJ91": (61.0, 6.0),
            "U 1": (59.330219, 18.058114),
        }
        rn_exact = {
            "N KJ91": (61.9211, 5.79769),
            "U 1": (59.34, 18.06),
            "N 435": (61.0467, 7.81245),
        }
        rn_bare = {
            "N 1": (60.397123, 5.323456),
        }
        doc, report = bp.build_points_data(
            records,
            official,
            rn_exact,
            rn_bare,
            version="2026.12.28-1",
            srd_sha256="a" * 64,
            rundata_net_commit="b" * 40,
            rundata_net_sha256="c" * 64,
            placed={"N KJ91": (60.3016, 6.1691)},
        )
        self.assertEqual(bp.validate_points_document(doc, REPO_ROOT), [])
        self.assertEqual(doc["points"]["n-kj91"], [60.3016, 6.1691, 2])
        self.assertEqual(doc["points"]["u-1"], [59.33022, 18.05811, 0])
        self.assertEqual(doc["points"]["n-1"], [60.39712, 5.32346, 1])
        self.assertNotIn("n-435", doc["points"])
        self.assertNotIn("u-2", doc["points"])
        self.assertEqual(list(doc["points"].keys()), sorted(doc["points"].keys()))
        self.assertEqual(report["placed"], 1)
        self.assertEqual(report["official"], 1)
        self.assertEqual(report["rundata_net"], 1)
        self.assertEqual(len(report["excluded_rundata_net"]), 1)
        self.assertEqual(report["missing_count"], 1)

        with tempfile.TemporaryDirectory() as tmp:
            out_path, digest, size = bp.write_points_output(doc, pathlib.Path(tmp))
            raw = out_path.read_bytes()
            self.assertEqual(len(raw), size)
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
            sha_text = (pathlib.Path(tmp) / "points.json.sha256").read_text(encoding="utf-8")
            self.assertEqual(sha_text, f"{digest}  points.json\n")

    def test_read_rundata_net_ignores_present_coordinates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = pathlib.Path(tmp) / "runes.sqlite3"
            conn = sqlite3.connect(str(db_path))
            conn.execute("CREATE TABLE signatures (id INTEGER PRIMARY KEY, signature_text TEXT)")
            conn.execute(
                "CREATE TABLE meta_information ("
                "signature_id INTEGER, latitude REAL, longitude REAL, "
                "present_latitude REAL, present_longitude REAL)"
            )
            conn.execute("INSERT INTO signatures VALUES (1, 'N 1 M'), (2, 'N 2')")
            conn.execute(
                "INSERT INTO meta_information VALUES "
                "(1, 60.397, 5.323, 59.9, 10.7), "
                "(2, NULL, NULL, 59.9, 10.7)"
            )
            conn.commit()
            conn.close()

            exact, bare_map = bp.read_rundata_net_coordinates(db_path)
            self.assertEqual(exact, {"N 1 M": (60.397, 5.323)})
            self.assertEqual(bare_map, {"N 1": (60.397, 5.323)})

    def test_all_placed_signa_exist_in_corpus(self) -> None:
        records = bp.load_corpus_records(REPO_ROOT)
        by_signum = {r["signum"] for r in records.values()}
        by_bare = {bp.bare_signum(r["rundata_signum"]) for r in records.values()}
        for sig in bp.PLACED:
            self.assertTrue(sig in by_signum or sig in by_bare, f"PLACED signum missing: {sig}")


if __name__ == "__main__":
    unittest.main()
