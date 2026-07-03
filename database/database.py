import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        # Ensure parent directory exists
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # 1. Table for Offline Checkpoints (Road Signs Database)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS offline_checkpoints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    road_info TEXT NOT NULL,
                    speed_limit INTEGER DEFAULT 0,
                    is_school_zone INTEGER DEFAULT 0,
                    is_railway_crossing INTEGER DEFAULT 0,
                    is_hospital INTEGER DEFAULT 0,
                    is_curve INTEGER DEFAULT 0
                )
            """)

            # 2. Index for coordinates to optimize geospatial bounding box queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_coordinates 
                ON offline_checkpoints(latitude, longitude)
            """)

            # 3. Table for Real-time System Detection Logs
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS detection_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    detected_sign TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    latitude REAL,
                    longitude REAL,
                    ocr_result TEXT,
                    source TEXT NOT NULL
                )
            """)
            conn.commit()

    def seed_checkpoints(self, locations: list[dict]):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Clear existing to avoid duplicate seeds during PoC runs
            cursor.execute("DELETE FROM offline_checkpoints")
            
            for loc in locations:
                cursor.execute("""
                    INSERT INTO offline_checkpoints (
                        latitude, longitude, road_info, speed_limit,
                        is_school_zone, is_railway_crossing, is_hospital, is_curve
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    loc.get('latitude'),
                    loc.get('longitude'),
                    loc.get('road_info', ''),
                    loc.get('speed_limit', 0),
                    1 if loc.get('is_school_zone') else 0,
                    1 if loc.get('is_railway_crossing') else 0,
                    1 if loc.get('is_hospital') else 0,
                    1 if loc.get('is_curve') else 0
                ))
            conn.commit()

    def insert_detection_log(self, sign: str, conf: float, lat: float, lon: float, ocr: str, source: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                INSERT INTO detection_logs (
                    timestamp, detected_sign, confidence, latitude, longitude, ocr_result, source
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (timestamp, sign, conf, lat, lon, ocr, source))
            conn.commit()

    def fetch_logs(self, limit: int = 50) -> list[dict]:
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT timestamp, detected_sign, confidence, latitude, longitude, ocr_result, source 
                FROM detection_logs 
                ORDER BY id DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
