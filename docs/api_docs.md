# API Documentation
## BharatADAS (Code Reference)

This document describes the primary code modules, classes, and function interfaces within the BharatADAS software suite.

---

### 1. Database Manager (`database/database.py`)

Handles interactions with SQLite database file `bharatadas.db`.

```python
class DatabaseManager:
    def __init__(self, db_path: str):
        """
        Initializes connections and creates tables if they do not exist.
        Args:
            db_path (str): Filepath to sqlite DB.
        """
    
    def seed_checkpoints(self, locations: list[dict]):
        """
        Seeds offline road warning coordinates.
        Args:
            locations (list): List of dicts with keys:
                              ['latitude', 'longitude', 'road_info', 'speed_limit', ...]
        """

    def insert_detection_log(self, sign: str, conf: float, lat: float, lon: float, ocr: str, source: str):
        """
        Logs a driver warning event.
        """

    def fetch_logs(self) -> list[tuple]:
        """
        Retrieves logs in reverse chronological order.
        """
```

---

### 2. GPS Receiver (`gps/gps_receiver.py`)

Handles decoding serial inputs from hardware or simulating values.

```python
class GPSReceiver:
    def __init__(self, port: str, baudrate: int, use_mock: bool = True, mock_route: list[dict] = None):
        """
        Args:
            port (str): Serial device path.
            baudrate (int): Baud speed.
            use_mock (bool): Toggle driving route simulation.
        """

    def get_location(self) -> dict:
        """
        Decodes incoming serial data or advances the simulation index.
        Returns:
            dict: {'latitude': float, 'longitude': float, 'heading': str, 'status': str}
        """
```

---

### 3. Offline Maps (`maps/offline_maps.py`)

Maintains location indexing and calculates proximities.

```python
class OfflineMapManager:
    def __init__(self, db_manager: DatabaseManager):
        """
        Args:
            db_manager (DatabaseManager): Shared database handler.
        """

    def find_nearest_marker(self, lat: float, lon: float, max_distance_meters: float = 50.0) -> dict:
        """
        Finds the closest warning node using a bounding box and Haversine math.
        Returns:
            dict: Target waypoint details or None.
        """
```

---

### 4. OCR Engine (`ocr/ocr_engine.py`)

Wrapper around PaddleOCR.

```python
class OCREngine:
    def __init__(self, languages: list[str]):
        """
        Loads multilingual PaddleOCR weights into memory.
        """

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Applies grayscale, bilateral denoise, and binarization filters.
        """

    def extract_text(self, cropped_img: np.ndarray) -> tuple[str, float]:
        """
        Processes cropped traffic sign to read text.
        Returns:
            tuple: (extracted_text_string, average_confidence)
        """
```

---

### 5. Voice Assistant (`voice/voice_assistant.py`)

Non-blocking TTS dispatch.

```python
class VoiceAssistant:
    def __init__(self, rate: int = 150, volume: float = 1.0):
        """
        Launches standard speaker thread.
        """

    def announce(self, message: str, priority: int = 1):
        """
        Pushes warning strings to the sound spooler queue.
        """

    def stop(self):
        """
        Closes worker threads.
        """
```

---

### 6. Inference Pipeline (`inference/pipeline.py`)

Central orchestrator.

```python
class InferencePipeline:
    def __init__(self, config_path: str):
        """
        Loads all engines, models, and databases based on configuration keys.
        """

    def run_cycle(self, frame: np.ndarray) -> dict:
        """
        Executes a single processing iteration:
          1. Detect signs using YOLOv8
          2. Run OCR on detected sign crops
          3. Read GPS
          4. Invoke offline map fallback on detection failure
          5. Speak alerts and log events
        Returns:
            dict: Map containing execution results (boxes, confidence, status, metrics).
        """
```
