# Model Optimization Guide
## BharatADAS (Edge Performance Tuning)

Running YOLOv8 and PaddleOCR simultaneously on a Raspberry Pi 4 is compute-intensive. This document details techniques to optimize CPU runtime, reduce latency, and minimize memory footprint.

---

### 1. YOLOv8 Format Conversion & Quantization

To run inference efficiently on the Pi's ARM Cortex-A72 cores, convert the PyTorch model (`.pt`) to optimized runtime backends:

```mermaid
graph LR
    PT[PyTorch .pt] -->|Export| ONNX[ONNX Model]
    ONNX -->|Quantize INT8| TFLite[TensorFlow Lite .tflite]
```

#### A. Export Script
Use the built-in exporter in `ultralytics`:
```python
from ultralytics import YOLO

# Load PyTorch weights
model = YOLO("models/best.pt")

# Export to ONNX (with dynamic dimensions if needed)
model.export(format="onnx")

# Export to TFLite (FP16 or INT8 quantized)
model.export(format="tflite", int8=True)
```

| Format | Inference Latency (Pi 4) | File Size | Memory Overhead |
|---|---|---|---|
| PyTorch FP32 | ~450ms | 6.5 MB | High |
| ONNX FP32 | ~280ms | 6.2 MB | Medium |
| TFLite FP16 | ~150ms | 3.2 MB | Low |
| **TFLite INT8** | **~85ms** | **1.8 MB** | **Extremely Low** |

---

### 2. OCR Optimization

PaddleOCR can be computationally heavy. Optimize it using these steps:
- **Mobile Backbones**: Configure PaddleOCR to use the lightweight MobileNetV3 backbone (`det_model_dir` & `rec_model_dir`) rather than heavy ResNet models.
- **Directional Classification**: Disable the angle classifier (`use_angle_cls=False`) if signs are mostly oriented upright. This eliminates one neural net pass.
- **Selective Crop Processing**: Only execute OCR when the bounding box area is larger than a specific threshold (e.g. $40 \times 40$ pixels) to avoid OCR running on tiny background noise.

---

### 3. Pipeline Runtime Optimization

- **Frame Skipping**: Run YOLO detection on every *second* or *third* camera frame. Keep displaying the raw frames at 15 FPS, but update bounding boxes and alerts at 5 Hz.
- **CPU Affinity & Thread Limits**: Limit PyTorch and OpenCV thread pools to prevent them from fighting over the Pi's 4 CPU cores:
  ```python
  import cv2
  import torch
  cv2.setNumThreads(2)
  torch.set_num_threads(2)
  ```
- **Resolution Downscaling**: Feed frames at $320 \times 320$ pixels to YOLO. This drastically cuts convolutions while preserving detection precision for nearby signs.
- **Dynamic RoI (Region of Interest)**: Crop and forward only the upper-left and upper-right segments of road frames if road signs are expected strictly along the roadside.
