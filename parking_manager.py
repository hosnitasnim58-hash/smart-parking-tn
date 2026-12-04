import os
import sqlite3
from datetime import datetime


class ParkingManager:
    def __init__(self, db_path="parking.db"):
        self.db_path = db_path
        self.records = []
        self.init_db()
        self.refresh_records()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plate TEXT NOT NULL,
                    entry_time TEXT NOT NULL,
                    exit_time TEXT,
                    duration TEXT,
                    status TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def refresh_records(self):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT plate, entry_time, exit_time, duration, status
                FROM records
                ORDER BY id ASC
                """
            )
            self.records = [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def _format_duration(entry_str, exit_str):
        fmt = "%Y-%m-%d %H:%M:%S"
        try:
            start = datetime.strptime(entry_str, fmt)
            end = datetime.strptime(exit_str, fmt)
            diff = end - start
            total_seconds = max(0, int(diff.total_seconds()))
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        except Exception:
            return "-"

    def process_vehicle(self, plate):
        clean_plate = (plate or "").strip().upper()
        if not clean_plate:
            return {"ok": False, "message": "Veuillez saisir ou scanner un numero de plaque."}

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, entry_time
                FROM records
                WHERE plate = ? AND status = 'PARKED'
                ORDER BY id DESC
                LIMIT 1
                """,
                (clean_plate,),
            )
            active = cursor.fetchone()

            if active:
                rec_id, entry_time = active
                duration = self._format_duration(entry_time, now_str)
                cursor.execute(
                    """
                    UPDATE records
                    SET exit_time = ?, duration = ?, status = 'EXITED'
                    WHERE id = ?
                    """,
                    (now_str, duration, rec_id),
                )
                conn.commit()
                self.refresh_records()
                return {
                    "ok": True,
                    "message": f"Sortie enregistree pour {clean_plate} (Duree: {duration}).",
                }

            cursor.execute(
                """
                INSERT INTO records (plate, entry_time, exit_time, duration, status)
                VALUES (?, ?, '', '', 'PARKED')
                """,
                (clean_plate, now_str),
            )
            conn.commit()
            self.refresh_records()
            return {
                "ok": True,
                "message": f"Entree enregistree pour {clean_plate} a {now_str}.",
            }
    def get_all_records(self):
        if hasattr(self, "records") and isinstance(self.records, list) and self.records:
            return list(reversed(self.records))
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name!='sqlite_sequence'")
                tables = [row[0] for row in cursor.fetchall()]
                if not tables:
                    return []
                cursor.execute(f"SELECT * FROM {tables[0]} ORDER BY rowid DESC")
                rows = cursor.fetchall()
                cols = [desc[0] for desc in cursor.description]
                return [dict(zip(cols, row)) for row in rows]
        except Exception:
            return []