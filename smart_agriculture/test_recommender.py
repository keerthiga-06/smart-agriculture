"""Run with: python -m unittest"""
import tempfile
import unittest
from pathlib import Path

from database import get_records, init_db, save_record
from recommender import load_crops, recommend, score_crop, validate_ph

WHEAT = {"soil_types": ["Loam"], "ph_min": 6.0, "ph_max": 7.5, "water_need": "Medium"}


class TestRules(unittest.TestCase):
    def test_full_match(self):
        self.assertEqual(score_crop(WHEAT, "Loam", 6.8, "Medium")[0], 100)

    def test_ph_limits(self):
        for ph, expected in [(6.0, 100), (7.5, 100), (5.5, 73), (8.0, 73), (5.4, 45)]:
            self.assertEqual(score_crop(WHEAT, "Loam", ph, "Medium")[0], expected, ph)

    def test_water_one_level_short(self):
        self.assertEqual(score_crop(WHEAT, "Loam", 6.8, "Low")[0], 77)

    def test_validation(self):
        self.assertFalse(validate_ph(None)[0])
        self.assertFalse(validate_ph(15)[0])
        self.assertTrue(validate_ph(3.5)[1])

    def test_season_filter(self):
        names = [r["crop"] for r in recommend(load_crops(), "Loam", 6.8, "Rabi", "Medium")]
        self.assertEqual(names, ["Wheat", "Chickpea"])

    def test_soil_filter(self):
        self.assertEqual(recommend(load_crops(), "Clay", 6.8, "Rabi", "High"), [])

    def test_save_and_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            init_db(path)
            save_record({"farm_label": "A", "soil_type": "Loam", "ph": 6.8, "season": "Rabi",
                         "water_level": "Low", "n_status": "Low", "p_status": "Low",
                         "k_status": "Low", "recommended_crops": "Wheat"}, path)
            self.assertEqual(get_records(path)[0]["farm_label"], "A")


if __name__ == "__main__":
    unittest.main()
