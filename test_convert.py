import csv
import json
import unittest
from pathlib import Path

import convert

REPO_DIR = Path(__file__).resolve().parent


class TestEvRangeConversions(unittest.TestCase):
    def test_wltp_anchor_factors_match_standards_json(self) -> None:
        data = json.loads((REPO_DIR / "standards.json").read_text(encoding="utf-8"))
        for std, meta in data["standards"].items():
            self.assertAlmostEqual(convert.TO_WLTP_FACTOR[std], meta["to_wltp_factor"], places=6)

        for slug, pair in data["pairs"].items():
            computed = convert.conversion_factor(pair["from"], pair["to"])
            self.assertAlmostEqual(computed, pair["factor"], places=5, msg=f"Mismatch on {slug}")

    def test_known_worked_examples(self) -> None:
        # 600 km CLTC -> 492 km WLTP, 421 km EPA (262 mi), 579 km NEDC
        self.assertEqual(round(convert.convert_range(600, "CLTC", "WLTP")), 492)
        self.assertEqual(round(convert.convert_range(600, "CLTC", "EPA")), 421)
        self.assertEqual(round(convert.convert_range(600, "CLTC", "EPA", "km", "mi")), 262)

        # 500 km WLTP -> 428 km EPA (266 mi), 610 km CLTC
        self.assertEqual(round(convert.convert_range(500, "WLTP", "EPA")), 428)
        self.assertEqual(round(convert.convert_range(500, "WLTP", "EPA", "km", "mi")), 266)
        self.assertEqual(round(convert.convert_range(500, "WLTP", "CLTC")), 610)

        # 500 km NEDC -> 425 km WLTP, 364 km EPA (226 mi)
        self.assertEqual(round(convert.convert_range(500, "NEDC", "WLTP")), 425)
        self.assertEqual(round(convert.convert_range(500, "NEDC", "EPA")), 364)
        self.assertEqual(round(convert.convert_range(500, "NEDC", "EPA", "km", "mi")), 226)

        # 800 km CLTC -> 656 km WLTP, 562 km EPA, 772 km NEDC
        all_800 = convert.convert_all(800, "CLTC", "km")
        self.assertEqual(all_800["WLTP"]["km"], 656)
        self.assertEqual(all_800["EPA"]["km"], 562)
        self.assertEqual(all_800["NEDC"]["km"], 772)

    def test_roundtrip_symmetry(self) -> None:
        for src in convert.STANDARDS:
            for dst in convert.STANDARDS:
                val = convert.convert_range(500, src, dst)
                back = convert.convert_range(val, dst, src)
                self.assertAlmostEqual(back, 500.0, places=6)

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            convert.convert_range(-10, "CLTC", "WLTP")
        with self.assertRaises(ValueError):
            convert.convert_range(500, "INVALID", "WLTP")
        with self.assertRaises(ValueError):
            convert.convert_unit(100, "km", "yards")

    def test_models_csv_integrity(self) -> None:
        with (REPO_DIR / "models.csv").open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        self.assertGreaterEqual(len(rows), 20)
        for row in rows:
            self.assertTrue(row["brand"] and row["model"])
            has_any_rating = any(
                row[col].strip()
                for col in ("official_cltc_km", "official_wltp_km", "official_epa_km", "official_nedc_km")
            )
            self.assertTrue(has_any_rating, f"Row missing ratings: {row}")


if __name__ == "__main__":
    unittest.main()
