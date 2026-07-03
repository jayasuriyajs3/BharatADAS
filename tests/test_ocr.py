import pytest
import numpy as np
from ocr.ocr_engine import OCREngine

def test_ocr_preprocess():
    engine = OCREngine(languages=["en"])
    
    # Create mock 3-channel BGR image
    dummy_img = np.zeros((100, 100, 3), dtype=np.uint8)
    
    processed = engine.preprocess_image(dummy_img)
    
    # Processed image should be single channel (grayscale binarized) and resized 2.0x (200x200)
    assert processed is not None
    assert len(processed.shape) == 2  # Grayscale
    assert processed.shape[0] == 200
    assert processed.shape[1] == 200

def test_ocr_extract_empty():
    engine = OCREngine(languages=["en"])
    
    text, conf = engine.extract_text(None)
    assert text == ""
    assert conf == 0.0

def test_mock_ocr_fallback():
    engine = OCREngine(languages=["en"])
    
    # 1. Create a dummy Red BGR image to test STOP sign mock fallback
    red_img = np.zeros((50, 50, 3), dtype=np.uint8)
    red_img[:, :, 2] = 220  # Channel 2 is Red in BGR
    
    text, conf = engine.extract_text(red_img)
    assert "STOP" in text
    assert conf > 0.90

    # 2. Create a dummy Yellow BGR image to test SPEED limit mock fallback
    yellow_img = np.zeros((50, 50, 3), dtype=np.uint8)
    yellow_img[:, :, 1] = 220  # Channel 1 is Green
    yellow_img[:, :, 2] = 220  # Channel 2 is Red (Red + Green = Yellow)
    
    text, conf = engine.extract_text(yellow_img)
    assert "SPEED LIMIT" in text
    assert conf > 0.80
