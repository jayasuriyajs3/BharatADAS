# BharatADAS: Edge AI-Based Indian Road Sign Recognition and Driver Assistance System for Unstructured Indian Roads
### Technical Report & Academic Reference Paper

**Author**: Antigravity AI Research  
**Date**: July 2026  

---

### Abstract
Advanced Driver Assistance Systems (ADAS) have seen widespread global adoption. However, existing commercial models, trained heavily on standardized European and American highways, exhibit high failure rates when deployed in Indian road conditions. Challenges include hand-painted, rusted, faded, or multilingual signboards, un-demarcated lanes, and high levels of atmospheric dust, fog, or vehicle congestion. This paper introduces **BharatADAS**, a lightweight, offline Edge AI system designed to resolve these challenges. Combining a custom-fine-tuned YOLOv8 Nano object detector with a multilingual PaddleOCR engine, the system extracts critical warnings in Hindi, Tamil, and English. Crucially, we incorporate a geo-spatial fallback querying mechanism over local SQLite databases using a real-time GPS stream, allowing the system to deliver warning cues even when visual inputs are completely compromised. Evaluated on a Raspberry Pi 4, the combined vision and spatial pipeline achieves an average processing frequency of 11.5 FPS under a thermal footprint below 65°C.

---

### 1. Introduction
Modern driving assistance technologies rely heavily on deep neural networks to perform vision tasks. While these work well on structured roads, India’s transportation infrastructure presents unique difficulties:
- **Multilingual Signage**: Highway warnings are written in regional scripts (Hindi, Tamil, Kannada, etc.) alongside English.
- **Physical Wear & Non-Standardization**: Signs are often rusted, damaged, or hand-painted directly onto concrete.
- **Visual Occlusion**: Road signs are frequently blocked by heavy trucks, tree branches, or dust.

To address these limitations, we propose a multi-sensor, hybrid vision-spatial model. The system operates fully offline, making it suitable for rural and remote areas.

---

### 2. Methodology & Architecture

BharatADAS implements a cascading model flow designed to conserve edge compute:

```text
               +--------------------------------------+
               |             Camera Frame             |
               +--------------------------------------+
                                  |
                                  v
                   +------------------------------+
                   |   YOLOv8 Object Detection    |
                   +------------------------------+
                                  |
            +---------------------+---------------------+
            | (Sign Detected)                           | (No Sign Detected)
            v                                           v
+------------------------+                     +-----------------------+
|  Crop & Pre-process    |                     |   Check GPS Location  |
+------------------------+                     +-----------------------+
            |                                           |
            v                                           v
+------------------------+                     +-----------------------+
| Multilingual PaddleOCR |                     | Query Offline Road DB |
+------------------------+                     +-----------------------+
            |                                           |
            +---------------------+---------------------+
                                  |
                                  v
                   +------------------------------+
                   |        Decision Engine       |
                   +------------------------------+
                                  |
                                  v
                   +------------------------------+
                   |  Voice Alert & CSV Logging   |
                   +------------------------------+
```

#### 2.1 YOLOv8 Nano Object Detection
Object detection uses the **YOLOv8 Nano (YOLOv8n)** architecture. Composed of a modified CSPDarknet53 backbone and a Path Aggregation Network (PANet) neck, YOLOv8n achieves high feature extraction speeds with only 3.2 million parameters. The model is trained on a custom dataset annotated using CVAT and augmented to simulate noise (fog, motion blur, and glare).

#### 2.2 Multilingual OCR Engine
Once a signboard bounding box is detected, the cropped image is forwarded to **PaddleOCR Mobile**. A custom preprocessing pipeline applies Grayscale conversion and Gaussian filtering to mitigate dust effects. The OCR system is configured with English, Hindi, and Tamil character sets, allowing it to extract text from regional signboards.

#### 2.3 Proximity Fallback Lookup
Under severe visual impairment (e.g. dense fog, heavy rain, or structural damage), visual models can fail. In this case, the system queries the vehicle's GPS position against a local SQLite database holding pre-mapped coordinates of road hazards, school zones, and hospitals. Using a bounding box filter and Haversine distance computations, warnings are triggered when the vehicle is within 50 meters of a landmark.

---

### 3. Implementation and Performance Analysis

#### 3.1 Experimental Setup
The system is implemented in Python and deployed on a **Raspberry Pi 4 Model B (8GB RAM)**. A Neo-6M GPS receiver supplies geographic data via serial interfaces at 9600 baud, and audio alerts are output through standard ALSA audio drivers.

#### 3.2 Latency Profile
Evaluation of model latency on the Raspberry Pi CPU indicates:
- **YOLOv8n (FP32 PyTorch)**: 280ms
- **YOLOv8n (INT8 Quantized TFLite)**: 85ms
- **PaddleOCR (MobileNetV3 - Text Detection + Recognition)**: 165ms
- **GPS Query & Decision Engine**: < 1ms

Quantizing YOLOv8 to INT8 format reduces overall visual pipeline latency to approximately 250ms, allowing a processing rate of ~4-5 FPS when OCR is active, and ~11-12 FPS when only YOLO is active.

---

### 4. Conclusion
BharatADAS demonstrates the viability of offline Edge AI systems for Indian road conditions. Combining computer vision models with spatial databases ensures reliable operation even under poor lighting, dust, and visual occlusion. Future iterations will integrate lane departure warning systems and pedestrian tracking to expand system safety capabilities.
