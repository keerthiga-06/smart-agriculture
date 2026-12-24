"""Farm record storage using SQLite."""
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

DB_FILE = Path(__file__).with_name("farm_records.db")
FIELDS = ["farm_label", "date", "soil_type", "ph", "season", "water_level",
          "n_status", "p_status", "k_status", "recommended_crops"]


def init_db(path=DB_FILE):
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS farm_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farm_label TEXT NOT NULL, date TEXT, soil_type TEXT, ph REAL,
            season TEXT, water_level TEXT, n_status TEXT, p_status TEXT,
            k_status TEXT, recommended_crops TEXT)""")


def save_record(record, path=DB_FILE):
    record = {**record, "date": date.today().isoformat()}
    placeholders = ", ".join("?" for _ in FIELDS)
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute(
            f"INSERT INTO farm_records ({', '.join(FIELDS)}) VALUES ({placeholders})",
            [record[field] for field in FIELDS])


def get_records(path=DB_FILE):
    with closing(sqlite3.connect(path)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM farm_records ORDER BY record_id DESC")
        return [dict(row) for row in rows]
