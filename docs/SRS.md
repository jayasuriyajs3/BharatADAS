# Software Requirements Specification (SRS)
## Project: BharatADAS (Edge AI-Based Driver Assistance for Indian Roads)

### 1. Introduction
BharatADAS is an Advanced Driver Assistance System (ADAS) optimized for edge deployment on low-cost, offline hardware (Raspberry Pi 4). The system is built specifically to handle the unique challenges of Indian road environments: damaged, hand-painted, multilingual, or partially obscured traffic signs, and poor environmental conditions (dust, fog, nighttime, rural areas).

### 2. Objectives
- Perform real-time detection of 12 critical Indian road signs.
- Provide multilingual text extraction (English, Hindi, Tamil) for sub-signboards.
- Emit low-latency voice warnings.
- Provide a robust spatial fallback querying system using local databases when visual inputs are compromised.
- Display a real-time dashboard monitoring hardware limits (CPU, RAM, FPS).

---

### 3. System Scope & Boundaries
- **Detection Classes**: `STOP`, `GO SLOW`, `SCHOOL AHEAD`, `NO PARKING`, `ONE WAY`, `SPEED LIMIT`, `LEFT TURN`, `RIGHT TURN`, `SHARP CURVE`, `RAILWAY CROSSING`, `HOSPITAL`, `U TURN`.
- **Operating Environment**: Fully offline. No internet connectivity required for model inference or map checks.
- **Hardware Profile**: Raspberry Pi 4 Model B (4GB or 8GB RAM), standard USB camera (640x480 resolution @ 15-30fps), 5V/3A Power Supply, USB/Aux Speaker, serial GPS module (e.g. Neo-6M).

---

### 4. Functional Requirements

#### FR-1: Real-Time Bounding Box Detection
- The system must capture video streams at up to 15 FPS.
- The object detection module (YOLOv8 Nano) must locate bounding boxes for road signs with a class confidence score.

#### FR-2: Multilingual Optical Character Recognition (OCR)
- If a road sign is detected with a confidence exceeding `0.45`, the system must crop the detected region.
- PaddleOCR must run on the cropped sign to extract text in English, Hindi, or Tamil.

#### FR-3: GPS & Spatial Offline Database Lookups
- The system must query GPS coordinate streams (NMEA `$GPRMC` or `$GPGGA` sentences) at 1 Hz.
- If no road sign is detected OR if the visual detection confidence is below the threshold, the spatial module must calculate distance to pre-mapped offline points of interest.
- If the vehicle is within 50 meters of a recorded database coordinate (e.g., a known hospital or speed limit zone), a fallback alert must trigger.

#### FR-4: Driver Audio Alerts
- Synthesized voice alerts (using `pyttsx3`) must run in a background thread to prevent GUI frame blocking.
- TTS text must be dynamically generated based on signs (e.g., *"Reduce speed, school zone ahead"*).

#### FR-5: Dashboard GUI
- A Streamlit page must display:
  - Live video output with annotated bounding boxes.
  - Latency parameters (Detection time, OCR time, System FPS).
  - Current status (vision detections, GPS fallback info).
  - Historical table log of road signs with export utility.

---

### 5. Non-Functional Requirements

#### NFR-1: Edge Hardware Latency
- The pipeline must target an inference pipeline cycle of under 100ms on Raspberry Pi 4 using optimization techniques (e.g., TFLite or ONNX).
- Combined YOLO + OCR processing must not block the system for more than 500ms.

#### NFR-2: Offline Reliability
- The system must function completely without cellular network connectivity.

#### NFR-3: Power Constraint
- The application must operate stably within the standard 15W power limit of the Raspberry Pi 4 to prevent thermal throttling.

#### NFR-4: Accuracy Metrics
- YOLO model: mAP@0.5 >= 0.82.
- OCR Accuracy: >= 85% for standard printed texts.
