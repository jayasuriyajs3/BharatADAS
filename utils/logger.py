import os
import csv
from datetime import datetime

class CSVLogger:
    def __init__(self, log_dir: str, filename: str):
        self.log_dir = log_dir
        self.filename = filename
        self.filepath = os.path.join(self.log_dir, self.filename)
        
        # Ensure log directory exists
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)

        # Initialize CSV header if file doesn't exist
        if not os.path.exists(self.filepath):
            self._write_header()

    def _write_header(self):
        headers = [
            "Date", "Time", "Detected Sign", "Confidence", 
            "Latitude", "Longitude", "OCR Result", "Source"
        ]
        with open(self.filepath, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)

    def log_detection(self, sign: str, confidence: float, lat: float, lon: float, ocr_result: str, source: str):
        """
        Appends a detection event row to the CSV log.
        """
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")

        # Format values
        conf_str = f"{confidence:.2f}"
        lat_str = f"{lat:.6f}" if lat is not None else ""
        lon_str = f"{lon:.6f}" if lon is not None else ""

        row = [date_str, time_str, sign, conf_str, lat_str, lon_str, ocr_result, source]

        try:
            with open(self.filepath, mode='a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
        except Exception as e:
            print(f"Failed to write to CSV log: {e}")
