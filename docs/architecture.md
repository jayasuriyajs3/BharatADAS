# System Architecture
## BharatADAS (Advanced Driver Assistance System)

This document describes the structural components, data flows, and concurrency model of BharatADAS.

---

### 1. High-Level Architecture Diagram

The system employs a multi-threaded architecture to decouple high-latency modules (OCR, Voice alerts, GPS reads) from the core video frame ingestion thread.

```mermaid
graph TD
    %% Hardware inputs
    cam[USB Camera / Video Stream] -->|RAW Frame| Pipeline[Inference Pipeline]
    gps[Neo-6M GPS Module] -->|NMEA Serial Stream| GPSReceiver[GPS Receiver Component]
    
    %% Core Modules
    subgraph Core Pipeline
        Pipeline -->|Crop Image| OCR[PaddleOCR Engine]
        Pipeline -->|Coordinates| MapEngine[Offline Map Engine]
        GPSReceiver -->|Current Lat, Lon| MapEngine
        MapEngine <-->|Spatial Query| LocalDB[(SQLite Local Database)]
    end

    %% Models
    subgraph AI Processing
        Pipeline <-->|Predict Frame| YOLO[YOLOv8 Nano Model]
    end

    %% Output Modules
    OCR -->|Text Output| Decision[Decision Engine]
    YOLO -->|Confidence & Class| Decision
    MapEngine -->|Fallback Road Cues| Decision

    %% Alerting and logging
    Decision -->|Voice Request| Voice[Voice Queue Manager]
    Decision -->|Log Entry| Logger[CSV Logging Utility]
    Decision -->|GUI Context| GUI[Streamlit UI Dashboard]
    
    Voice -->|Audio Alerts| Speakers[USB/Aux Speaker]
    Logger -->|Append Log| CSV[(CSV Log File)]
    GUI -->|Render Stream| Screen[Display Screen]
```

---

### 2. Component Explanations

#### A. Video Ingestion & Detection Core (`inference/pipeline.py`)
This component pulls frames from the OpenCV `VideoCapture` object. The YOLOv8 model analyzes the downsampled frame (640x480) for bounding boxes. If a bounding box has high confidence, the detection is sent to the OCR module.

#### B. Spatial Lookup Engine (`maps/offline_maps.py` + `database/database.py`)
Maintains a local SQLite database holding coordinate points representing hazardous zones, speed traps, and roadside services. If vision confidence drops (due to fog, dust, or damage) or no signs are found, the engine queries the SQLite DB using a Haversine spatial query for any waypoint within 50 meters.

#### C. Multilingual OCR Engine (`ocr/ocr_engine.py`)
Extracts text from cropped bounding box images using PaddleOCR. Preprocessing filters (Grayscale conversion, Gaussian Denoising, Otsu Binarization) are applied first to enhance hand-painted and dusty sign readability.

#### D. Voice Queue Manager (`voice/voice_assistant.py`)
TTS synthesis can block the main execution thread by several seconds. The voice assistant handles requests using a background thread and a python `queue.Queue`. Duplicate alerts inside a window of 5 seconds are discarded to prevent alerting fatigue.

#### E. CSV Logging & Stats (`utils/logger.py` & `utils/metrics.py`)
Maintains diagnostic and telemetry records. Telemetry counts system loops, calculation latency, and CPU/RAM usage to verify Raspberry Pi stability.
