import os
import cv2
import numpy as np

def create_synthetic_sign_dataset():
    base_dir = "dataset"
    train_img_dir = os.path.join(base_dir, "train", "images")
    train_lbl_dir = os.path.join(base_dir, "train", "labels")
    val_img_dir = os.path.join(base_dir, "val", "images")
    val_lbl_dir = os.path.join(base_dir, "val", "labels")

    for d in [train_img_dir, train_lbl_dir, val_img_dir, val_lbl_dir]:
        os.makedirs(d, exist_ok=True)

    # We will generate 3 simple training images and 3 validation images of size 256x256
    # Image size parameters
    w, h = 256, 256

    # Data structure: (filename, class_id, shape_type, color_bgr, text)
    samples = [
        ("stop_sign_1.jpg", 0, "octagon", (40, 40, 220), "STOP", True),       # Class 0: STOP
        ("speed_limit_40.jpg", 5, "circle", (40, 220, 220), "40", True),     # Class 5: SPEED_LIMIT
        ("hospital_sign.jpg", 10, "square", (220, 40, 40), "H", True),       # Class 10: HOSPITAL
        # Val samples
        ("stop_sign_val.jpg", 0, "octagon", (40, 40, 220), "STOP", False),
        ("speed_val.jpg", 5, "circle", (40, 220, 220), "40", False),
        ("hospital_val.jpg", 10, "square", (220, 40, 40), "H", False),
    ]

    for name, class_id, shape, color, text, is_train in samples:
        # Create a background with some random noise
        img = np.random.randint(100, 150, (h, w, 3), dtype=np.uint8)

        # Let's draw the sign at the center
        cx, cy = 128, 128
        r = 60 # sign radius

        # Bounding box coordinates
        x_min = cx - r
        y_min = cy - r
        x_max = cx + r
        y_max = cy + r

        if shape == "octagon":
            # Draw octagon points
            pts = np.array([
                [cx - r//2, cy - r], [cx + r//2, cy - r],
                [cx + r, cy - r//2], [cx + r, cy + r//2],
                [cx + r//2, cy + r], [cx - r//2, cy + r],
                [cx - r, cy + r//2], [cx - r, cy - r//2]
            ], np.int32)
            cv2.fillPoly(img, [pts], color)
        elif shape == "circle":
            cv2.circle(img, (cx, cy), r, color, -1)
            # Add black border
            cv2.circle(img, (cx, cy), r, (0, 0, 0), 4)
        elif shape == "square":
            cv2.rectangle(img, (x_min, y_min), (x_max, y_max), color, -1)

        # Draw the text at center of sign
        cv2.putText(img, text, (cx - r//2, cy + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)

        # Save image
        img_dir = train_img_dir if is_train else val_img_dir
        cv2.imwrite(os.path.join(img_dir, name), img)

        # Calculate normalized YOLO coordinates: x_center, y_center, width, height (0 to 1)
        x_center = cx / w
        y_center = cy / h
        box_w = (r * 2) / w
        box_h = (r * 2) / h

        # Save label text file
        lbl_dir = train_lbl_dir if is_train else val_lbl_dir
        txt_name = name.replace(".jpg", ".txt")
        with open(os.path.join(lbl_dir, txt_name), "w") as f:
            f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {box_w:.6f} {box_h:.6f}\n")

    # Create data.yaml
    yaml_content = f"""path: {os.path.abspath(base_dir)}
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
"""
    with open(os.path.join(base_dir, "data.yaml"), "w") as f:
        f.write(yaml_content)

    print("Synthetic dataset created successfully at 'dataset/'.")

if __name__ == "__main__":
    create_synthetic_sign_dataset()
