# Testing Strategy
## BharatADAS (Verification Plan)

This document describes the testing protocols, unit test structures, hardware mocking setups, and verification metrics for the BharatADAS system.

---

### 1. Test Architecture

We utilize `pytest` to structure, run, and evaluate all verification checkpoints. 

```text
tests/
├── conftest.py          # Shared fixtures (temp database, config, mock drivers)
├── test_gps.py          # Serial parsing & mock GPS route tracking tests
├── test_maps.py         # SQLite bounding box queries & distance math tests
└── test_ocr.py          # Multilingual OCR text extraction unit tests
```

---

### 2. Testing Layers

#### A. Unit Tests
- **GPS Serial Parsing**: Feeds mock NMEA strings (e.g. `$GPRMC,092750.000,A,1301.350,N,07756.780,E,0.224,113.71,030726,,,A*6B`) into the receiver buffer and asserts that coordinates decode correctly into `latitude: 13.0225` and `longitude: 77.9463`.
- **Haversine Distance**: Tests coordinate calculations. Verifies that two points separated by 30 meters trigger proximity flags, whereas points separated by 100 meters do not.
- **Database CRUD**: Verifies that database connections insert logs, query records, and fetch logs without locking.

#### B. Mocking Hardware Dependencies
To ensure the test suite runs on continuous integration servers or development laptops:
- **Speech Synthesis (`pyttsx3`)**: We mock the `pyttsx3.init()` loop so testing does not attempt to play physical voice audio through sound cards.
- **Serial Ports (`serial.Serial`)**: We use standard Python `unittest.mock` to intercept serial port reads.
- **YOLO & OCR Engine Models**: We run unit tests against lightweight placeholder weights, or pass synthetic arrays to test inference processing logic.

---

### 3. Integration Testing Scenarios

1. **System Startup**: Asserts that config files load, databases initialize, and cameras connect.
2. **Standard Vision Loop**: Simulates receiving a frame containing a high-confidence road sign. Asserts that the bounding box is detected, cropped, OCR text is processed, a voice alert is spooled, and logs are saved.
3. **Low-Confidence Fallback Loop**: Simulates receiving a frame with low-confidence detections. Asserts that the pipeline queries the GPS module, fetches database landmarks within 50 meters, and announces spatial information instead.
4. **Performance Benchmark Test**: Loops 100 mock frames to evaluate average cycle latency, CPU load, and memory usage.

---

### 4. Running the Tests
Execute the tests using:
```bash
pytest tests/ -v
```
