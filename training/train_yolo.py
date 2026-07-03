import os
import argparse
import logging
from ultralytics import YOLO

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def train_yolo(data_yaml: str, epochs: int, batch_size: int, imgsz: int, model_name: str, output_dir: str):
    """
    Trains a YOLOv8 model for road sign detection on the specified dataset.
    """
    logging.info("Starting YOLOv8 Training Script...")
    logging.info(f"Configuration: Data YAML={data_yaml}, Epochs={epochs}, Batch={batch_size}, ImageSize={imgsz}")
    
    # 1. Initialize YOLOv8 Model
    # We choose the ultra-lightweight yolov8n (nano) model suitable for edge deployments.
    logging.info(f"Loading base weights: {model_name}...")
    model = YOLO(model_name)

    # 2. Execute Training
    # Saves checkpoints automatically to runs/detect/train/
    try:
        import torch
        device = 0 if torch.cuda.is_available() else "cpu"
        logging.info(f"Using training device: {device}")
        
        logging.info("Initiating model training loop...")
        results = model.train(
            data=data_yaml,
            epochs=epochs,
            batch=batch_size,
            imgsz=imgsz,
            project=output_dir,
            name="bharatadas_yolov8n",
            device=device,
            workers=4,
            save=True,
            exist_ok=True
        )
        logging.info("YOLOv8 Training successfully completed!")
        
        # 3. Validation Checkpoints
        logging.info("Evaluating model metrics on validation set...")
        metrics = model.val()
        logging.info(f"Evaluation Metrics:")
        logging.info(f" - mAP@0.5: {metrics.box.map50:.4f}")
        logging.info(f" - mAP@0.5:0.95: {metrics.box.map:.4f}")
        logging.info(f" - Precision: {metrics.box.mp:.4f}")
        logging.info(f" - Recall: {metrics.box.mr:.4f}")

        # 4. Model Export / Compile
        # Export the trained PyTorch weights to optimized formats (ONNX, TFLite) for Edge AI deployment
        best_pt_path = os.path.join(output_dir, "bharatadas_yolov8n", "weights", "best.pt")
        if os.path.exists(best_pt_path):
            logging.info(f"Trained PyTorch weights saved at: {best_pt_path}")
            logging.info("Exporting trained model to edge optimized formats...")
            
            # Load the best trained model checkpoint
            best_model = YOLO(best_pt_path)
            
            # Export to ONNX format
            logging.info("Exporting to ONNX...")
            onnx_path = best_model.export(format="onnx")
            logging.info(f"ONNX model saved at: {onnx_path}")
            
            # Export to TFLite format
            logging.info("Exporting to TFLite...")
            tflite_path = best_model.export(format="tflite", int8=True)
            logging.info(f"TFLite INT8 model saved at: {tflite_path}")
        else:
            logging.warning("Could not locate best.pt for optimization compilation.")

    except Exception as e:
        logging.error(f"An error occurred during training or optimization export: {e}")
        logging.info("Ensure PyTorch CUDA, dataset folders, and correct YAML layouts are configured.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="BharatADAS YOLOv8 Training Script")
    parser.add_argument("--data", type=str, default="../dataset/data.yaml", help="Path to data.yaml dataset config")
    parser.add_argument("--epochs", type=int, default=100, help="Number of training epochs")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--imgsz", type=int, default=640, help="Image input resolution size")
    parser.add_argument("--model", type=str, default="yolov8n.pt", help="Pretrained weights name/path")
    parser.add_argument("--output", type=str, default="runs", help="Project output folder directory")
    
    args = parser.parse_args()
    
    train_yolo(
        data_yaml=args.data,
        epochs=args.epochs,
        batch_size=args.batch,
        imgsz=args.imgsz,
        model_name=args.model,
        output_dir=args.output
    )
