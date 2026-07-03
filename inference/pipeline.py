import time
import os
import cv2
import yaml
import logging
from ultralytics import YOLO
from database.database import DatabaseManager
from gps.gps_receiver import GPSReceiver
from maps.offline_maps import OfflineMapManager
from ocr.ocr_engine import OCREngine
from voice.voice_assistant import VoiceAssistant
from utils.logger import CSVLogger
from utils.metrics import SystemMetrics

class InferencePipeline:
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config = self._load_config()
        
        # 1. Initialize System Metrics
        self.metrics = SystemMetrics()
        
        # 2. Initialize Database & Seed data
        db_cfg = self.config['database']
        self.db = DatabaseManager(db_path=db_cfg['db_path'])
        self._seed_initial_data()

        # 3. Initialize GPS Receiver
        gps_cfg = self.config['gps']
        self.gps = GPSReceiver(
            port=gps_cfg['port'],
            baudrate=gps_cfg['baudrate'],
            timeout=gps_cfg['timeout'],
            use_mock=gps_cfg['use_mock'],
            mock_route=gps_cfg['mock_route']
        )

        # 4. Initialize Spatial Map queries
        self.maps = OfflineMapManager(self.db)

        # 5. Initialize OCR Engine
        ocr_cfg = self.config['ocr']
        self.ocr = OCREngine(
            languages=ocr_cfg['languages'],
            conf_threshold=ocr_cfg['conf_threshold']
        )

        # 6. Initialize Voice Alerts
        voice_cfg = self.config['voice']
        self.voice = VoiceAssistant(
            rate=voice_cfg['rate'],
            volume=voice_cfg['volume'],
            voice_index=voice_cfg['voice_index']
        )

        # 7. Initialize CSV logger
        log_cfg = self.config['logging']
        self.logger = CSVLogger(
            log_dir=log_cfg['log_dir'],
            filename=log_cfg['csv_filename']
        )

        # 8. Load YOLOv8 Model
        yolo_cfg = self.config['yolo']
        self.yolo_conf = yolo_cfg['conf_threshold']
        self.model = None
        self._init_yolo(yolo_cfg)

    def _load_config(self) -> dict:
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def _init_yolo(self, yolo_cfg):
        # We attempt to load trained weights, then standard weights, then fall back to mock
        model_paths = [
            yolo_cfg['model_path'],
            yolo_cfg['fallback_model_path'],
            "yolov8n.pt"  # absolute fallback which automatically downloads if missing
        ]

        for path in model_paths:
            if path and (os.path.exists(path) or path == "yolov8n.pt"):
                try:
                    logging.info(f"Attempting to load YOLOv8 weights from: {path}")
                    self.model = YOLO(path)
                    logging.info(f"YOLOv8 loaded successfully from {path}")
                    break
                except Exception as e:
                    logging.warning(f"Failed to load YOLO model from {path}: {e}")
        
        if self.model is None:
            logging.error("No YOLOv8 weights loaded. Vision will operate in simulated mode.")

    def _seed_initial_data(self):
        """
        Seeds standard landmark checkpoints in the database.
        Locations are situated near the simulated GPS route coordinates.
        """
        # Seeding coordinates corresponding to the mock trajectory in config.yaml
        mock_checkpoints = [
            {
                'latitude': 13.0136,
                'longitude': 77.5679,
                'road_info': 'Speed limit zone near Indian Institute of Science',
                'speed_limit': 40,
                'is_school_zone': False,
                'is_railway_crossing': False,
                'is_hospital': False,
                'is_curve': False
            },
            {
                'latitude': 13.0146,
                'longitude': 77.5686,
                'road_info': 'Kendriya Vidyalaya School Zone',
                'speed_limit': 20,
                'is_school_zone': True,
                'is_railway_crossing': False,
                'is_hospital': False,
                'is_curve': False
            },
            {
                'latitude': 13.0151,
                'longitude': 77.5691,
                'road_info': 'M. S. Ramaiah Hospital Clinic',
                'speed_limit': 30,
                'is_school_zone': False,
                'is_railway_crossing': False,
                'is_hospital': True,
                'is_curve': False
            },
            {
                'latitude': 13.0161,
                'longitude': 77.5702,
                'road_info': 'Hairpin Curve near flyover junction',
                'speed_limit': 30,
                'is_school_zone': False,
                'is_railway_crossing': False,
                'is_hospital': False,
                'is_curve': True
            },
            {
                'latitude': 13.0169,
                'longitude': 77.5711,
                'road_info': 'Level Railway Crossing at Outer Ring Road',
                'speed_limit': 15,
                'is_school_zone': False,
                'is_railway_crossing': True,
                'is_hospital': False,
                'is_curve': False
            }
        ]
        self.db.seed_checkpoints(mock_checkpoints)

    def run_cycle(self, frame) -> dict:
        """
        Processes a single loop of the BharatADAS system logic.
        """
        cycle_start = time.time()
        self.metrics.update_fps()
        
        # Result dictionary to expose details to Streamlit UI
        output = {
            'detections': [],
            'ocr_text': "",
            'gps_data': None,
            'fallback_triggered': False,
            'fallback_info': None,
            'announcement': "",
            'system_fps': 0.0,
            'latencies': {}
        }

        # 1. Capture current position
        gps_start = time.time()
        gps_data = self.gps.get_location()
        output['gps_data'] = gps_data
        self.metrics.set_latency('gps_query', time.time() - gps_start)

        # 2. Object Detection Pass
        yolo_start = time.time()
        detections_found = False
        
        annotated_frame = None
        if frame is not None and self.model is not None:
            # Predict frame bounding boxes
            results = self.model.predict(frame, conf=self.yolo_conf, verbose=False)
            self.metrics.set_latency('yolo', time.time() - yolo_start)
            
            if results and len(results[0].boxes) > 0:
                detections_found = True
                annotated_frame = results[0].plot()
                
                # Extract detected items
                for box in results[0].boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    xyxy = box.xyxy[0].tolist()
                    
                    # Convert boundary boxes coordinates
                    x1, y1, x2, y2 = map(int, xyxy)
                    
                    # Map standard COCO names if using pretrained model, or map custom names
                    class_name = self.model.names[cls_id].upper()
                    # If we use standard yolov8n, coco index 11 is 'stop sign'
                    if class_name == 'STOP SIGN':
                        class_name = 'STOP'
                    
                    # Crop sign region from source frame
                    sign_crop = frame[y1:y2, x1:x2]
                    
                    # 3. Multilingual OCR execution
                    ocr_start = time.time()
                    ocr_text, ocr_conf = self.ocr.extract_text(sign_crop)
                    self.metrics.set_latency('ocr', time.time() - ocr_start)
                    
                    output['detections'].append({
                        'class': class_name,
                        'confidence': conf,
                        'box': [x1, y1, x2, y2],
                        'ocr_text': ocr_text
                    })

                    # Voice Notification Dispatch
                    alert_msg = f"{class_name} Sign Detected."
                    if ocr_text:
                        alert_msg += f" Text reads: {ocr_text}"
                        output['ocr_text'] = ocr_text

                    self.voice.announce(alert_msg)
                    output['announcement'] = alert_msg

                    # Log detection to SQLite database and CSV file
                    self.db.insert_detection_log(
                        sign=class_name,
                        conf=conf,
                        lat=gps_data['latitude'],
                        lon=gps_data['longitude'],
                        ocr=ocr_text,
                        source='Camera'
                    )
                    self.logger.log_detection(
                        sign=class_name,
                        confidence=conf,
                        lat=gps_data['latitude'],
                        lon=gps_data['longitude'],
                        ocr_result=ocr_text,
                        source='Camera'
                    )
        else:
            self.metrics.set_latency('yolo', 0.0)
            self.metrics.set_latency('ocr', 0.0)

        # 4. Fallback Logic: Check proximity to offline database markers
        # Triggered when no vision detections are present or confidence is low
        if not detections_found:
            lat = gps_data['latitude']
            lon = gps_data['longitude']
            
            # Query nearest road marker within 50 meters
            marker = self.maps.find_nearest_marker(lat, lon, max_distance_meters=50.0)
            
            if marker:
                output['fallback_triggered'] = True
                output['fallback_info'] = marker
                
                # Build descriptive speech notice
                info_msg = ""
                marker_type = "Road Marker"
                
                if marker.get('is_school_zone'):
                    info_msg = "School zone ahead. Reduce speed."
                    marker_type = "SCHOOL_AHEAD"
                elif marker.get('is_railway_crossing'):
                    info_msg = "Railway crossing ahead. Stop, look, and listen."
                    marker_type = "RAILWAY_CROSSING"
                elif marker.get('is_hospital'):
                    info_msg = "Hospital zone ahead. Silence zone, no honking."
                    marker_type = "HOSPITAL"
                elif marker.get('is_curve'):
                    info_msg = "Sharp curve ahead. Slow down."
                    marker_type = "SHARP_CURVE"
                elif marker.get('speed_limit') > 0:
                    info_msg = f"Speed limit {marker['speed_limit']} kilometers per hour ahead."
                    marker_type = f"SPEED_LIMIT_{marker['speed_limit']}"
                else:
                    info_msg = f"Alert: {marker['road_info']}"
                    marker_type = "GENERAL_WARNING"

                self.voice.announce(info_msg)
                output['announcement'] = info_msg

                # Log database fallback event
                self.db.insert_detection_log(
                    sign=marker_type,
                    conf=1.0,
                    lat=lat,
                    lon=lon,
                    ocr=marker['road_info'],
                    source='Offline Map'
                )
                self.logger.log_detection(
                    sign=marker_type,
                    confidence=1.0,
                    lat=lat,
                    lon=lon,
                    ocr_result=marker['road_info'],
                    source='Offline Map'
                )

        # Complete cycle latencies
        self.metrics.set_latency('total', time.time() - cycle_start)
        
        output['system_fps'] = self.metrics.get_fps()
        output['latencies'] = self.metrics.get_latencies()
        output['annotated_frame'] = annotated_frame if annotated_frame is not None else frame

        return output

    def shutdown(self):
        """
        Releases devices and stops running helper threads.
        """
        self.voice.stop()
        self.gps.close()
        logging.info("BharatADAS Inference pipeline shutdown clean.")
