# BharatADAS: Edge AI-Based Indian Road Sign Recognition and Driver Assistance System

BharatADAS is a complete Proof of Concept (PoC) of an offline, Edge AI-powered Advanced Driver Assistance System (ADAS) specifically designed for the unique challenges of Indian roads (faded/damaged/multilingual signs, dust, fog, and rural environments).

The system runs fully offline and features a **cascading AI pipeline**:
1. **Real-time Road Sign Detection**: YOLOv8 Nano identifies traffic signs.
2. **Multilingual OCR Extraction**: PaddleOCR extracts regional script sub-texts (Tamil, Hindi, English).
3. **Proximity Fallback Lookups**: Checks serial/mock GPS data against a local SQLite database to provide warnings even when vision is completely degraded.
4. **Non-Blocking TTS Audio**: Speech notifications dispatched in background thread queues.

---

## 📁 Repository Structure

```text
BharatADAS/
├── config/
│   └── config.yaml            # Port, threshold, speech rate & mock route configurations
├── database/
│   └── database.py            # SQLite DB schema, seeding routines & log writing
├── docs/                      # Complete 25-deliverable documentation suite
│   ├── SRS.md                 # Software Requirements Specification
│   ├── architecture.md        # System Architecture & Mermaid diagrams
│   ├── database_design.md     # SQLite schemas & spatial query mathematics
│   ├── dataset_guide.md       # IDD, Mapillary, and Custom dataset info
│   ├── annotation_guide.md    # Labeling best practices (Roboflow, CVAT, YOLO format)
│   ├── deployment_guide.md    # Raspberry Pi 4 OS, camera, audio, & service settings
│   ├── optimization_guide.md  # ONNX, INT8 TFLite, thread tuning & frame skipping
│   ├── api_docs.md            # Modules, classes, methods & parameters specifications
│   ├── testing_strategy.md    # pytest design & hardware mocking rules
│   ├── research_paper.md      # Academic/Research paper style technical report
│   └── ppt_content.md         # Slide-by-slide project presentation content
├── gps/
│   └── gps_receiver.py        # Hardware serial NMEA decoder + route simulator
├── gui/
│   └── app.py                 # Streamlit-based premium dark driver dashboard
├── inference/
│   └── pipeline.py            # Main pipeline coordinator
├── ocr/
│   └── ocr_engine.py          # Preprocessing image filters + PaddleOCR interface
├── tests/                     # Automated pytest testing suite
│   ├── conftest.py            # Shared isolated database fixtures
│   ├── test_gps.py            # Serial GPS sentence decoding checks
│   ├── test_maps.py           # Haversine distance & database queries checks
│   └── test_ocr.py            # Contrast filter & fallback text parsing checks
├── training/
│   └── train_yolo.py          # YOLOv8 training loop and export tool
├── voice/
│   └── voice_assistant.py     # Multi-threaded pyttsx3 voice queue manager
├── utils/
│   ├── logger.py              # Event recorder writing to CSV
│   └── metrics.py             # System telemetry tracking (FPS, latency, CPU/RAM)
├── main.py                    # Unified launch script
└── requirements.txt           # Package dependencies list
```

---

## 🚀 Setup and Installation

### Prerequisites
- Python 3.11 or later
- Camera (Built-in Webcam or USB Camera)
- Audio system (Speakers/Headphones)

### 1. Installation Steps
1. Clone the repository and navigate to the project directory:
   ```bash
   cd BharatADAS
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🎯 Running the System

### 1. Launching the Driver Dashboard (Demo Mode)
Run the main startup script:
```bash
python main.py
```
This launches a local Streamlit dashboard (usually at `http://localhost:8501`).
* **Simulator Route**: Evaluates GPS coordinate triggers near standard checkpoints (School zone, Hospital, curves) using a simulated drive path in Bengaluru.
* **Camera Input**: Connects to the local webcam to scan for traffic signboards.
* **Static Test Signboard**: Cycles between mock signboards to display bounding box detection and text extraction overlays in real time.

### 2. Training the YOLOv8 Detector
To fine-tune a model on your custom dataset (following the coordinates layout described in [dataset_guide.md](file:///c:/Users/Jayasuriya/Desktop/tata/docs/dataset_guide.md)):
```bash
python training/train_yolo.py --data dataset/data.yaml --epochs 100 --batch 16
```
This automatically validates training checkpoints and compiles PyTorch weights to optimized ONNX and INT8 TFLite formats inside the `runs/` directory.

### 3. Running Automated Tests
Run the unit testing suite to verify spatial mathematics, GPS string decoding, and OCR fallbacks:
```bash
pytest tests/ -v
```
