# Presentation Slide Deck Outline
## Project: BharatADAS (Edge AI-Based Indian Road Sign Assistant)

This document contains slide-by-slide content, layout recommendations, and speaker notes for a project presentation.

---

### Slide 1: Title Slide
* **Title**: BharatADAS
* **Subtitle**: Edge AI-Based Indian Road Sign Recognition and Driver Assistance System for Unstructured Indian Roads
* **Details**: Offline ADAS deployed on Raspberry Pi 4
* **Presenter Info**: [Your Name / Team Name]
* **Speaker Notes**:
  > "Hello everyone. Today, I'll present BharatADAS, an Advanced Driver Assistance System tailored specifically to the unique visual and structural challenges of Indian roads."

---

### Slide 2: The Challenge
* **Title**: Challenges in the Indian Road Ecosystem
* **Bullet Points**:
  - **Multilingual Contexts**: Signboards in English, Hindi, and Tamil scripts.
  - **Infrastructure Wear**: Faded, hand-painted, or damaged poles.
  - **Environmental Factors**: Atmospheric dust, heavy monsoon rain, and dense fog.
  - **Occlusion**: Traffic congestion and foliage blocking standard signs.
* **Visual**: A comparison table: European Highway vs. Indian National Highway.
* **Speaker Notes**:
  > "Standard commercial ADAS systems fail in India because they are trained on clean, standardized, monolingual European/American signs. BharatADAS addresses these challenges through a hybrid vision-spatial pipeline."

---

### Slide 3: Hardware Profile
* **Title**: Edge Hardware Target
* **Bullet Points**:
  - **Processor**: Raspberry Pi 4 Model B (4GB or 8GB RAM).
  - **Ingestion**: Standard UVC USB Camera (640x480 resolution).
  - **Telemetry**: Neo-6M GPS Module connected via serial GPIO.
  - **Audio Out**: ALSA USB/Aux speaker for voice warnings.
  - **Power Budget**: Under 15 Watts (fully mobile).
* **Speaker Notes**:
  > "We designed the system to run on low-power, inexpensive edge hardware, ensuring it can operate entirely offline without relying on cell towers or cloud services."

---

### Slide 4: System Architecture
* **Title**: Modular Data Flow & Pipeline
* **Bullet Points**:
  - **Primary Vision Path**: Captures frame -> YOLOv8n object detection -> Crops detected regions.
  - **Secondary Character Path**: PaddleOCR extracts local languages from crops.
  - **Fallback Path**: Visual confidence drops -> Query GPS -> SQLite local database retrieves nearest landmark information.
  - **Output Thread**: pyttsx3 voice alerts and CSV log writing.
* **Visual**: Mermaid diagram showing parallel threads.
* **Speaker Notes**:
  > "By decoupling the camera frame loop from high-latency OCR and Text-to-Speech processes, the dashboard remains responsive while handling intensive edge processing."

---

### Slide 5: Core AI Pipeline: YOLOv8 + PaddleOCR
* **Title**: Combining Object Detection & Character Recognition
* **Bullet Points**:
  - **YOLOv8 Nano**: Locates bounding boxes for 12 core sign classes (STOP, Speed Limit, Curve, etc.).
  - **PaddleOCR**: Lightweight MobileNetV3 backbone reads regional script text (Hindi, Tamil, English).
  - **Image Preprocessing**: Applying grayscale conversion, bilateral denoising, and contrast adjustments to clear up dusty or faded signage.
* **Speaker Notes**:
  > "We use YOLOv8 Nano for detection and PaddleOCR for reading text. Preprocessing the cropped sign images helps clean up glare and dust before OCR analysis."

---

### Slide 6: Spatial GPS Fallback
* **Title**: Geographic Fallback Querying
* **Bullet Points**:
  - **Concept**: A digital safety net when vision is compromised by bad weather or damaged signs.
  - **Local Datastore**: Local SQLite table (`offline_checkpoints`) indexing road properties.
  - **Mathematical Model**: Bounding box queries followed by Haversine calculations.
  - **Trigger Radius**: Standardized warning window set to 50 meters.
* **Speaker Notes**:
  > "If the camera is obscured by fog or rain, our system falls back to GPS coordinates. It calculates the vehicle's proximity to pre-mapped signs and triggers voice warnings accordingly."

---

### Slide 7: Model Optimization & Quantization
* **Title**: Achieving Real-Time Performance on Edge CPU
* **Bullet Points**:
  - **Model Compilations**: Exporting PyTorch weights (`.pt`) to ONNX and TensorFlow Lite formats.
  - **Quantization**: INT8 quantization reduces model size from 6.5MB to 1.8MB.
  - **Speed Gains**: Latency drops from 280ms to 85ms on the Pi 4 CPU.
  - **Resource Management**: Frame skipping and CPU core affinity configurations limit resource contention.
* **Speaker Notes**:
  > "Converting PyTorch models to INT8 quantized TFLite models on the Pi 4 reduces detection latency to just 85 milliseconds, making real-time edge driver warnings possible."

---

### Slide 8: Interactive Streamlit GUI
* **Title**: Real-Time Driver Dashboard
* **Bullet Points**:
  - **Live Streaming**: Bounding boxes and OCR text overlaid directly on the video feed.
  - **System Health Monitor**: Live charts for CPU/RAM usage and FPS tracking.
  - **Interactive Map**: Folium-powered display showing vehicle coordinates and nearby road hazards.
  - **Audit Logs**: Live CSV-exportable database logs.
* **Speaker Notes**:
  > "Our dashboard provides drivers with clear visual overlays, real-time log reviews, and system resource monitors to track hardware stability."

---

### Slide 9: Demonstration Walkthrough
* **Title**: Running the Simulation
* **Bullet Points**:
  - **Visual Feed**: Demonstrating detection on mock road sign inputs.
  - **Mock Route**: Simulating GPS movement along a route in Bengaluru.
  - **Speech Warning Logs**: Verifying voice alerts when signs are detected or fallback matches are found.
  - **CSV Export**: Confirming log file generation.
* **Speaker Notes**:
  > "We developed a simulator route to test and demonstrate system capabilities without needing physical hardware, ensuring easy developer validation."

---

### Slide 10: Future Vision
* **Title**: Road Ahead & Commercial Application
* **Bullet Points**:
  - **Multi-task Expansion**: Adding lane tracking, traffic lights, and pedestrian warnings.
  - **Hardware Acceleration**: Porting models to Hailo AI or Google Coral TPU coprocessors.
  - **Cloud Syncing**: Syncing local driver logs back to fleet servers when Wi-Fi is available.
  - **Vehicle Integration**: Connecting directly to CAN bus interfaces to auto-apply brakes near STOP sign events.
* **Speaker Notes**:
  > "For future work, we plan to support dedicated accelerators like Google Coral TPUs and integrate CAN bus capabilities to build an active-response driver safety system."
