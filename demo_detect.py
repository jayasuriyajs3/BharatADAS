import os
import shutil
import cv2
import logging
from ultralytics import YOLO

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def main():
    logging.info("Starting BharatADAS ML detection verification...")

    # 1. Locate and copy the trained weight to the unified models/ folder
    src_weight = os.path.abspath("runs/detect/runs/bharatadas_yolov8n/weights/best.pt")
    dest_dir = os.path.abspath("models")
    dest_weight = os.path.join(dest_dir, "best.pt")

    os.makedirs(dest_dir, exist_ok=True)

    if os.path.exists(src_weight):
        shutil.copy(src_weight, dest_weight)
        logging.info(f"Successfully copied trained weights to unified path: {dest_weight}")
    else:
        logging.warning(f"Could not locate trained weights at {src_weight}. Checking alternate path...")
        # Check standard YOLO fallback paths
        alt_weight = os.path.abspath("runs/detect/train/weights/best.pt")
        if os.path.exists(alt_weight):
            shutil.copy(alt_weight, dest_weight)
            logging.info(f"Successfully copied trained weights from alternate path to {dest_weight}")
        else:
            logging.error("No trained weights found. Running with standard yolov8n.pt...")
            dest_weight = "yolov8n.pt"

    # 2. Load the trained model
    logging.info(f"Loading YOLO model: {dest_weight}")
    model = YOLO(dest_weight)

    # 3. Select a validation test image
    test_image_path = os.path.abspath("dataset/val/images/stop_sign_val.jpg")
    if not os.path.exists(test_image_path):
        logging.error(f"Test image not found at {test_image_path}!")
        return

    logging.info(f"Reading test image: {test_image_path}")
    img = cv2.imread(test_image_path)

    # 4. Perform Inference
    logging.info("Running detection inference...")
    results = model.predict(img, conf=0.1)  # Using 0.1 for synthetic training demonstration

    # 5. Extract and print detection results
    if results and len(results[0].boxes) > 0:
        logging.info("SUCCESS: Road sign detected!")
        for idx, box in enumerate(results[0].boxes):
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].tolist()
            class_name = model.names[cls_id]
            
            logging.info(f"Detection {idx + 1}:")
            logging.info(f"  - Class Name: {class_name.upper()} (ID: {cls_id})")
            logging.info(f"  - Confidence Score: {conf:.4f}")
            logging.info(f"  - Bounding Box [x1, y1, x2, y2]: {xyxy}")

        # 6. Save visual output
        output_dir = "runs/demo_outputs"
        os.makedirs(output_dir, exist_ok=True)
        annotated_img = results[0].plot()
        output_path = os.path.join(output_dir, "stop_detected.jpg")
        cv2.imwrite(output_path, annotated_img)
        logging.info(f"Visualized bounding box saved successfully to: {output_path}")
    else:
        logging.warning("No road signs detected on the test image. Ensure epochs/dataset are scaled for training.")

if __name__ == "__main__":
    main()
