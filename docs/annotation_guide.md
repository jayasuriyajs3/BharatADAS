# Annotation Guide
## BharatADAS (Bounding Box labeling Guidelines)

This guide provides standards for annotating road sign images to train the YOLOv8 object detector.

---

### 1. Labeling Tools

We recommend using one of the following open-source or browser utilities:
- **CVAT (Computer Vision Annotation Tool)**: Excellent for collaborative team tasks and multi-frame video tracking.
- **Roboflow**: Best for immediate online augmentations, automated format conversion, and export.
- **LabelImg**: Desktop offline utility for rapid individual annotations. Saves output directly to YOLO format (`.txt`).

---

### 2. Annotation Rules (Bounding Box Best Practices)

#### A. Tight Bounding Boxes
- Draw boxes as tightly as possible around the road sign margins.
- Do not include support poles, surrounding trees, or sky unless they are inside the sign boundary.

#### B. Partially Obscured / Hidden Signs
- If a road sign is partially blocked (by leaves, branches, or dirt), draw the bounding box around the **entire estimated boundary** of the sign, provided at least 30% of the sign remains visible.
- If less than 30% is visible, skip annotating it as it may inject noise into training.

#### C. Multilingual and Hand-Painted Signboards
- In India, many rural boards are hand-painted. Treat them as standard signs if they match any of the 12 classes.
- For multilingual signs, enclose the entire sign graphic and text in the bounding box (OCR will read text from this cropped box).

---

### 3. Annotation Output Format (YOLO v8)

YOLO requires a single text file (`.txt`) for each image file (`.jpg`).
The text file format is:
`<class_id> <x_center> <y_center> <width> <height>`

- `class_id`: Numeric index of the sign class (0 to 11).
- Coordinates must be **normalized** relative to image width and height (values between `0.0` and `1.0`).

#### Example:
For an image of size $1000 \times 1000$ pixels, containing a `STOP` sign (class 0) centered at $(500, 400)$ with a width of $200$ and height of $200$:
- `x_center` = $500 / 1000 = 0.500000$
- `y_center` = $400 / 1000 = 0.400000$
- `width` = $200 / 1000 = 0.200000$
- `height` = $200 / 1000 = 0.200000$

The matching text file line:
```text
0 0.500000 0.400000 0.200000 0.200000
```
