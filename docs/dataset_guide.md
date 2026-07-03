# Dataset Preparation Guide
## BharatADAS (Indian Traffic Sign Recognition)

To train a robust YOLOv8 model capable of operating under challenging Indian road conditions, we combine standard driving datasets with a custom-built, augmented target dataset.

---

### 1. Dataset Components

The training dataset is structured as follows:

| Dataset | Purpose | Coverage Details |
|---|---|---|
| **Indian Driving Dataset (IDD)** | Primary context | Indian road signs, unstructured roads, high-density traffic, hand-drawn signboards, and multilingual signs. |
| **Mapillary Vistas / BDD100K** | Generalization | Standard geometric European/US sign formats, varying illumination (night/sunset), and clear weather profiles. |
| **Custom Dataset (Target)** | Specific local classes | Hand-painted signs, village boards (Hindi/Tamil/English), speed limits (faded/rusted), and partially hidden objects. |

---

### 2. Custom Dataset Acquisition & Augmentation

We target **1,000 custom local images** representing the following target classes:
1. `STOP`
2. `GO SLOW`
3. `SCHOOL AHEAD`
4. `NO PARKING`
5. `ONE WAY`
6. `SPEED LIMIT`
7. `LEFT TURN`
8. `RIGHT TURN`
9. `SHARP CURVE`
10. `RAILWAY CROSSING`
11. `HOSPITAL`
12. `U TURN`

#### Augmentation Pipeline:
To simulate complex external road phenomena, apply the following transforms:
* **Brightness Adjustment**: Random scale factor between $[0.6, 1.4]$ to simulate high glare, midday sun, and headlight reflections.
* **Gaussian Blur / Motion Blur**: Kernel size $3 \times 3$ or $5 \times 5$ to model camera vibration and driving speeds.
* **Rain/Mist Filters**: Synthetic noise layers to mimic heavy monsoon conditions.
* **Dust/Fog Emulation**: Contrast compression to recreate dusty rural environments.
* **Geometric Rotations**: Rotation bounds $[-10^\circ, 10^\circ]$ to handle slanted poles.

---

### 3. Folder Layout for YOLOv8 Training

YOLOv8 requires structured directories matching this layout:

```text
dataset/
├── data.yaml              # Dataset classes & folder pointers
├── train/
│   ├── images/            # Training raw frames (e.g. 0001.jpg)
│   └── labels/            # Training YOLO format TXT files (e.g. 0001.txt)
└── val/
    ├── images/            # Validation raw frames
    └── labels/            # Validation YOLO format TXT files
```

#### Class Index Mapping in `data.yaml`:
```yaml
path: ../dataset # Path relative to YOLO workspace
train: train/images
val: val/images

nc: 12
names:
  0: STOP
  1: GO_SLOW
  2: SCHOOL_AHEAD
  3: NO_PARKING
  4: ONE_WAY
  5: SPEED_LIMIT
  6: LEFT_TURN
  7: RIGHT_TURN
  8: SHARP_CURVE
  9: RAILWAY_CROSSING
  10: HOSPITAL
  11: U_TURN
```
