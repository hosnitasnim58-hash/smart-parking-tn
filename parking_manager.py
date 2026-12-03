from datetime import datetime
import json
import os


class ParkingManager:
    def __init__(self, data_file="parking_records.json"):
        self.data_file = data_file
        self.records = self.load_records()

    def load_records(self):
        if not os.path.exists(self.data_file):
            return []
        try:
            with open(self.data_file, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except Exception:
            return []

    def save_records(self):
        with open(self.data_file, "w", encoding="utf-8") as file:
            json.dump(self.records, file, ensure_ascii=False, indent=2)

    def find_active_entry(self, plate):
        clean_plate = plate.strip().upper()
        for record in reversed(self.records):
            if record.get("plate") == clean_plate and record.get("status") == "IN":
                return record
        return None

    def register_entry(self, plate):
        clean_plate = plate.strip().upper()
        if not clean_plate:
            return False, "No plate number detected."

        existing = self.find_active_entry(clean_plate)
        if existing is not None:
            return False, f"Plate {clean_plate} is already inside since {existing.get('entry_time')}."

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_record = {
            "plate": clean_plate,
            "entry_time": now_str,
            "exit_time": "",
            "duration": "-",
            "status": "IN",
        }
        self.records.append(new_record)
        self.save_records()
        return True, f"Entry recorded for {clean_plate} at {now_str}."

    def register_exit(self, plate):
        clean_plate = plate.strip().upper()
        if not clean_plate:
            return False, "No plate number detected."

        active = self.find_active_entry(clean_plate)
        if active is None:
            return False, f"No active entry found for plate {clean_plate}."

        now = datetime.now()
        now_str = now.strftime("%Y-%m-%d %H:%M:%S")

        try:
            entry_dt = datetime.strptime(active["entry_time"], "%Y-%m-%d %H:%M:%S")
            diff = now - entry_dt
            total_seconds = max(0, int(diff.total_seconds()))
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            duration_str = f"{hours:02d}h {minutes:02d}m {seconds:02d}s"
        except Exception:
            duration_str = "N/A"

        active["exit_time"] = now_str
        active["duration"] = duration_str
        active["status"] = "OUT"
        self.save_records()
        return True, f"Exit recorded for {clean_plate}. Duration: {duration_str}."

    def get_all_records(self):
        return list(reversed(self.records))