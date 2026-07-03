import streamlit as st
import cv2
import numpy as np
import time
import os
import pandas as pd
import folium
from streamlit_folium import folium_static
from inference.pipeline import InferencePipeline

# Set Page Config for wide layout and custom title
st.set_page_config(
    page_title="BHARAT-ADAS // GROUND STATION",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Advanced Cockpit HUD Styling (High-Density Dark Theme)
CUSTOM_STYLE = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Share+Tech+Mono&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    
    /* Root colors & dark backdrop */
    .stApp {
        background: radial-gradient(circle at 50% 50%, #080d1a 0%, #030408 100%) !important;
        font-family: 'Space Grotesk', sans-serif;
        color: #00f5ff;
    }
    
    /* Futuristic HUD Header */
    .hud-header {
        background: linear-gradient(135deg, rgba(13, 27, 42, 0.9) 0%, rgba(15, 23, 42, 0.9) 100%);
        border: 2px solid #00f5ff;
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 0 20px rgba(0, 245, 255, 0.15);
        position: relative;
        overflow: hidden;
    }
    .hud-header::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 3px;
        background: linear-gradient(90deg, #00f5ff, #8a2be2, #ff007f);
    }
    .hud-title {
        font-family: 'Orbitron', sans-serif;
        font-weight: 900;
        font-size: 2.2rem;
        letter-spacing: 3px;
        text-shadow: 0 0 8px rgba(0, 245, 255, 0.5);
        background: linear-gradient(to right, #00f5ff, #c77dff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hud-sub {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.9rem;
        color: #94a3b8;
        margin-top: 0.2rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .hud-status-badge {
        font-family: 'Share Tech Mono', monospace;
        position: absolute;
        right: 20px;
        top: 25px;
        border: 1px solid #39ff14;
        padding: 4px 12px;
        border-radius: 4px;
        color: #39ff14;
        background: rgba(57, 255, 20, 0.08);
        box-shadow: 0 0 8px rgba(57, 255, 20, 0.25);
        animation: blink 1.5s infinite;
    }

    @keyframes blink {
        0% { opacity: 0.4; }
        50% { opacity: 1.0; }
        100% { opacity: 0.4; }
    }
    
    /* Neon Glow HUD Cards */
    .hud-card {
        background: rgba(10, 20, 38, 0.6) !important;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(0, 245, 255, 0.18) !important;
        border-radius: 12px !important;
        padding: 1.2rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.55);
    }
    .hud-card-title {
        font-family: 'Orbitron', sans-serif;
        font-weight: 700;
        font-size: 0.9rem;
        letter-spacing: 2px;
        color: #f1f5f9;
        border-bottom: 1px solid rgba(0, 245, 255, 0.2);
        padding-bottom: 0.4rem;
        margin-bottom: 0.8rem;
        text-transform: uppercase;
    }

    /* Warning Overlay Box Styling */
    .hud-alert-banner {
        padding: 1rem;
        border-radius: 8px;
        font-family: 'Orbitron', sans-serif;
        font-weight: 900;
        font-size: 1.25rem;
        text-align: center;
        margin-bottom: 1rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        border: 2px solid;
    }
    .alert-hud-vision {
        background: rgba(0, 245, 255, 0.08);
        border-color: #00f5ff;
        color: #00f5ff;
        box-shadow: 0 0 15px rgba(0, 245, 255, 0.25);
    }
    .alert-hud-fallback {
        background: rgba(255, 110, 0, 0.08);
        border-color: #ff6e00;
        color: #ff6e00;
        box-shadow: 0 0 15px rgba(255, 110, 0, 0.25);
        animation: shake 0.5s ease-in-out;
    }
    .alert-hud-scanning {
        background: rgba(57, 255, 20, 0.04);
        border-color: #39ff14;
        color: #39ff14;
    }
    .alert-hud-paused {
        background: rgba(148, 163, 184, 0.05);
        border-color: #94a3b8;
        color: #94a3b8;
    }

    /* Customize Streamlit native components */
    div[data-testid="stMetricValue"] {
        font-family: 'Share Tech Mono', monospace !important;
        font-size: 1.8rem !important;
        color: #00f5ff !important;
        text-shadow: 0 0 5px rgba(0, 245, 255, 0.3);
    }
    div[data-testid="stMetricLabel"] {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #94a3b8 !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Status indicators */
    .status-dot {
        height: 8px;
        width: 8px;
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
    }
    .status-active { background-color: #39ff14; box-shadow: 0 0 8px #39ff14; }
    .status-inactive { background-color: #ff0055; box-shadow: 0 0 8px #ff0055; }
    
    /* Table modifications */
    .dataframe {
        background-color: #0a0e1a !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(0, 245, 255, 0.2) !important;
    }
</style>
<div class="hud-header">
    <h1 class="hud-title">BHARAT-ADAS // GROUND COCKPIT</h1>
    <div class="hud-sub">Edge AI Multi-Sensor Fusion Pipeline</div>
    <div class="hud-status-badge">TELEM ACTIVE</div>
</div>
"""
st.markdown(CUSTOM_STYLE, unsafe_allow_html=True)

# Initialize Session State
if 'pipeline' not in st.session_state:
    try:
        config_path = os.path.abspath("config/config.yaml")
        st.session_state.pipeline = InferencePipeline(config_path=config_path)
    except Exception as e:
        st.error(f"Error loading pipeline engines: {e}")
        st.session_state.pipeline = None

if 'running' not in st.session_state:
    st.session_state.running = False

if 'vision_mode' not in st.session_state:
    st.session_state.vision_mode = "Simulator Route"

# Sidebar controls (Expanded, high-density telemetry configuration panel)
with st.sidebar:
    st.markdown('<div class="hud-card"><div class="hud-card-title">🕹️ MISSION MASTER</div>', unsafe_allow_html=True)
    
    run_btn = st.button("▶️ ARM ADAS PIPELINE", use_container_width=True, type="primary")
    stop_btn = st.button("⏹️ DISARM PIPELINE", use_container_width=True)
    
    if run_btn:
        st.session_state.running = True
    if stop_btn:
        st.session_state.running = False

    st.markdown("---")
    vision_mode = st.selectbox(
        "📷 INPUT CHANNEL SENSOR",
        ["Simulator Route", "Camera Input", "Static Test Signboard"],
        index=0
    )
    st.session_state.vision_mode = vision_mode
    st.markdown('</div>', unsafe_allow_html=True)

    # Core AI Parameters (High Density sliders)
    st.markdown('<div class="hud-card"><div class="hud-card-title">🧠 CORE AI SENSORS</div>', unsafe_allow_html=True)
    yolo_conf = st.slider("🎯 YOLO Box Confidence", 0.05, 0.90, 0.20, 0.05)
    ocr_conf = st.slider("✍️ PaddleOCR Text Conf", 0.05, 0.90, 0.35, 0.05)
    
    if st.session_state.pipeline:
        st.session_state.pipeline.yolo_conf = yolo_conf
        st.session_state.pipeline.ocr.conf_threshold = ocr_conf
    st.markdown('</div>', unsafe_allow_html=True)

    # Audio alert manager
    st.markdown('<div class="hud-card"><div class="hud-card-title">🔊 AUDIO SPEECH HUB</div>', unsafe_allow_html=True)
    speaker_vol = st.slider("🔊 Voice Alert Volume", 0.0, 1.0, 1.0, 0.1)
    tts_rate = st.slider("⏱️ Speech Speed (WPM)", 100, 200, 150, 10)
    
    if st.session_state.pipeline:
        st.session_state.pipeline.voice.volume = speaker_vol
        st.session_state.pipeline.voice.rate = tts_rate
    st.markdown('</div>', unsafe_allow_html=True)

    # Hardware Status indicators
    st.markdown('<div class="hud-card"><div class="hud-card-title">🛠️ HARDWARE DIAGNOSTICS</div>', unsafe_allow_html=True)
    camera_status = '<span class="status-dot status-active"></span>CAMERA ON' if st.session_state.vision_mode != "Simulator Route" else '<span class="status-dot status-inactive"></span>CAMERA OFF'
    gps_status = '<span class="status-dot status-active"></span>GPS LOCK' if st.session_state.pipeline and not st.session_state.pipeline.gps.use_mock else '<span class="status-dot status-active"></span>GPS SIMULATOR'
    db_status = '<span class="status-dot status-active"></span>DB CONNECTED' if st.session_state.pipeline and st.session_state.pipeline.db else '<span class="status-dot status-inactive"></span>DB CLOSED'
    speaker_status = '<span class="status-dot status-active"></span>AUDIO ACTIVE'
    
    st.markdown(f"""
    *   {camera_status}
    *   {gps_status}
    *   {db_status}
    *   {speaker_status}
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Main Grid layout split
col_left, col_right = st.columns([1.3, 1.0], gap="large")

with col_left:
    # 1. Main visual console
    st.markdown('<div class="hud-card"><div class="hud-card-title">📺 PRIMARY HUD TACTICAL CONSOLE</div>', unsafe_allow_html=True)
    video_placeholder = st.empty()
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 2. Bounding Box & OCR Preprocessing Crops (Detailed Inspection Box)
    st.markdown('<div class="hud-card"><div class="hud-card-title">🔍 REAL-TIME SIGNBOARD INSPECTOR & PADDLEOCR CROP</div>', unsafe_allow_html=True)
    crop_col1, crop_col2 = st.columns(2)
    crop_view1 = crop_col1.empty()
    crop_view2 = crop_col2.empty()
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Active Warning HUD Banner
    alert_placeholder = st.empty()

with col_right:
    # 1. Hardware Metrics
    st.markdown('<div class="hud-card"><div class="hud-card-title">🖥️ COMPUTATIONAL LATENCIES</div>', unsafe_allow_html=True)
    metric_cols = st.columns(4)
    fps_val = metric_cols[0].empty()
    latency_val = metric_cols[1].empty()
    cpu_val = metric_cols[2].empty()
    ram_val = metric_cols[3].empty()
    st.markdown('</div>', unsafe_allow_html=True)

    # 2. Detailed GPS Telemetry cockpit
    st.markdown('<div class="hud-card"><div class="hud-card-title">🧭 VEHICLE MOTION LOCK</div>', unsafe_allow_html=True)
    telemetry_cols = st.columns(3)
    speed_val = telemetry_cols[0].empty()
    heading_val = telemetry_cols[1].empty()
    dist_to_hazard = telemetry_cols[2].empty()
    
    # Proximity warning bar
    proximity_bar_label = st.empty()
    proximity_bar = st.empty()
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 3. Folium Map Feed
    st.markdown('<div class="hud-card"><div class="hud-card-title">🛰️ SPACIAL RADAR NAVIGATION</div>', unsafe_allow_html=True)
    map_placeholder = st.empty()
    location_details = st.empty()
    st.markdown('</div>', unsafe_allow_html=True)

# Detections log index & CSV exporter
st.markdown("---")
st.markdown('<div class="hud-card"><div class="hud-card-title">📝 GEOGRAPHIC ADAS AUDIT INDEX</div>', unsafe_allow_html=True)
log_table_placeholder = st.empty()

# Add Download button for logs
if st.session_state.pipeline:
    logs = st.session_state.pipeline.db.fetch_logs(limit=100)
    if logs:
        df_logs = pd.DataFrame(logs)
        csv_data = df_logs.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 EXPORT ADAS CSV LOGGER INDEX",
            data=csv_data,
            file_name="bharatadas_detection_logs.csv",
            mime="text/csv",
            use_container_width=True
        )
st.markdown('</div>', unsafe_allow_html=True)


def generate_map(lat, lon, source, status):
    m = folium.Map(location=[lat, lon], zoom_start=17, tiles="CartoDB dark_matter")
    
    # Vehicle location marker
    folium.Marker(
        [lat, lon],
        popup=f"Vehicle ({source})",
        icon=folium.Icon(color="cadetblue", icon="car", prefix="fa")
    ).add_to(m)

    # Seeded markers mapping
    if st.session_state.pipeline:
        with st.session_state.pipeline.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT latitude, longitude, road_info FROM offline_checkpoints")
            checkpoints = cursor.fetchall()
            for cp in checkpoints:
                folium.Marker(
                    [cp[0], cp[1]],
                    popup=cp[2],
                    icon=folium.Icon(color="red", icon="exclamation-circle", prefix="fa")
                ).add_to(m)
    return m

# Mock asset management
MOCK_SIGNS_DIR = "assets/mock_signs"
if not os.path.exists(MOCK_SIGNS_DIR):
    os.makedirs(MOCK_SIGNS_DIR)

def create_mock_images():
    stop_path = os.path.join(MOCK_SIGNS_DIR, "stop.jpg")
    if not os.path.exists(stop_path):
        img = np.zeros((300, 300, 3), dtype=np.uint8)
        img[:, :] = [40, 40, 220]
        cv2.putText(img, "STOP", (60, 160), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 8)
        cv2.imwrite(stop_path, img)

    speed_path = os.path.join(MOCK_SIGNS_DIR, "speed.jpg")
    if not os.path.exists(speed_path):
        img = np.zeros((300, 300, 3), dtype=np.uint8)
        img[:, :] = [40, 220, 220]
        cv2.putText(img, "SPEED 40", (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 5)
        cv2.imwrite(speed_path, img)

create_mock_images()

# Running processing loop
if st.session_state.running and st.session_state.pipeline:
    cap = None
    if st.session_state.vision_mode == "Camera Input":
        cam_idx = st.session_state.pipeline.config['camera']['source']
        cap = cv2.VideoCapture(cam_idx)
        if not cap.isOpened():
            st.sidebar.error("Camera channel access failure. Falling back.")
            st.session_state.vision_mode = "Simulator Route"
            cap = None

    step = 0
    # Setup mock velocities/speeds for telemetry
    sim_velocity = 30.0

    while st.session_state.running:
        step += 1
        frame = None
        
        if st.session_state.vision_mode == "Camera Input" and cap:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue
        elif st.session_state.vision_mode == "Static Test Signboard":
            img_name = "stop.jpg" if step % 2 == 0 else "speed.jpg"
            img_path = os.path.join(MOCK_SIGNS_DIR, img_name)
            frame = cv2.imread(img_path)
            time.sleep(1.0)
        else:
            frame = None
            time.sleep(1.5)

        # Pipeline loop
        output = st.session_state.pipeline.run_cycle(frame)
        
        # Display visual feeds
        if frame is not None:
            disp_frame = output.get('annotated_frame', frame)
            rgb_frame = cv2.cvtColor(disp_frame, cv2.COLOR_BGR2RGB)
            video_placeholder.image(rgb_frame, width=550)
            
            # Crop visuals inspection
            if output['detections']:
                first_det = output['detections'][0]
                box = first_det['box']
                sign_crop = frame[box[1]:box[3], box[0]:box[2]]
                
                # Show raw crop BGR to RGB
                rgb_crop = cv2.cvtColor(sign_crop, cv2.COLOR_BGR2RGB)
                crop_view1.image(rgb_crop, caption="Raw Signboard Bounding Box Crop", width=220)
                
                # Show binarized preprocessed crop
                binarized_crop = st.session_state.pipeline.ocr.preprocess_image(sign_crop)
                crop_view2.image(binarized_crop, caption="Binarized PaddleOCR Preprocessed", width=220)
            else:
                crop_view1.info("Scan Mode: No Visual Detections yet.")
                crop_view2.empty()
        else:
            # Simulated visual scanning animation
            black_frame = np.zeros((300, 500, 3), dtype=np.uint8)
            t = time.time()
            scan_line_y = int(150 + 80 * np.sin(t * 4))
            cv2.line(black_frame, (0, scan_line_y), (500, scan_line_y), (0, 245, 255), 2)
            cv2.line(black_frame, (0, scan_line_y - 2), (500, scan_line_y - 2), (0, 245, 255), 1)
            cv2.putText(black_frame, "HUD SCANNING FOR SIGNPOSTS...", (30, 160), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 245, 255), 1)
            video_placeholder.image(black_frame, width=550)
            crop_view1.info("Offline Radar Fallback Mode is active.")
            crop_view2.empty()

        # Update HUD Warning Banner
        if output['detections']:
            first_det = output['detections'][0]
            txt = f"🚨 VISION DETECTED: {first_det['class']}"
            if first_det['ocr_text']:
                txt += f" | TEXT READ: {first_det['ocr_text']}"
            alert_placeholder.markdown(f'<div class="hud-alert-banner alert-hud-vision">{txt}</div>', unsafe_allow_html=True)
            dist_to_hazard.metric("HAZARD RANGE", "Vision (Local)")
            proximity_bar_label.markdown("**Proximity Target Visual Range**")
            proximity_bar.progress(100)
            sim_velocity = 20.0  # Decelerate when sign seen
        elif output['fallback_triggered']:
            txt = f"🛰️ GPS FALLBACK: {output['announcement']}"
            alert_placeholder.markdown(f'<div class="hud-alert-banner alert-hud-fallback">{txt}</div>', unsafe_allow_html=True)
            
            # Fetch distance
            marker_dist = output['fallback_info'].get('distance', 0.0)
            dist_to_hazard.metric("HAZARD RANGE", f"{marker_dist:.1f} m")
            
            # Progress bar for distance
            proximity_bar_label.markdown(f"**Target Alert Proximity: {marker_dist:.1f} meters**")
            # Limit progress to 0-100% based on 50m trigger limit
            proximity_pct = int(max(0, min(100, (50.0 - marker_dist) / 50.0 * 100.0)))
            proximity_bar.progress(proximity_pct)
            
            # Speed change simulation near hazard
            sim_velocity = float(output['fallback_info'].get('speed_limit', 15.0))
        else:
            alert_placeholder.markdown('<div class="hud-alert-banner alert-hud-scanning">🟢 SCANNING ACTIVE - SAFE ROAD</div>', unsafe_allow_html=True)
            dist_to_hazard.metric("HAZARD RANGE", "CLEAR")
            proximity_bar_label.markdown("**Active Scans: Radar Sweep Clear**")
            proximity_bar.progress(0)
            sim_velocity = 55.0  # Maintain cruise speed

        # Metrics values
        fps_val.metric("FPS", f"{output['system_fps']:.1f}")
        latencies = output.get('latencies', {})
        total_lat = latencies.get('total', 0.0)
        latency_val.metric("LATENCY", f"{total_lat:.1f} ms")
        
        cpu = st.session_state.pipeline.metrics.get_cpu_usage()
        ram_pct, ram_gb = st.session_state.pipeline.metrics.get_ram_usage()
        
        cpu_val.metric("CPU", f"{cpu:.1f} %")
        ram_val.metric("RAM", f"{ram_pct:.1f} %")

        # Telemetry cockpit
        speed_val.metric("SPEED", f"{sim_velocity:.1f} km/h")
        gps_info = output['gps_data']
        if gps_info:
            lat = gps_info['latitude']
            lon = gps_info['longitude']
            heading_val.metric("HEADING", f"{gps_info['heading']}")
            
            with map_placeholder.container():
                folium_map = generate_map(lat, lon, gps_info['source'], gps_info['status'])
                folium_static(folium_map, width=450, height=300)
            
            location_details.markdown(f"""
                *   Coordinate Lock: `{lat:.6f}, {lon:.6f}`
                *   GPS Ingestion Mode: `{gps_info['source']} ({gps_info['status']})`
            """)

        # Logs table refresh
        logs = st.session_state.pipeline.db.fetch_logs(limit=8)
        if logs:
            df = pd.DataFrame(logs)
            log_table_placeholder.dataframe(df, use_container_width=True)

    if cap:
        cap.release()
else:
    # Idle HUD State
    video_placeholder.info("ADAS Ground Cockpit disarmed. Toggle 'ARM ADAS PIPELINE' to initialize telemetry feeds.")
    alert_placeholder.markdown('<div class="hud-alert-banner alert-hud-paused">⚪ PILOT INTERFACE DISARMED</div>', unsafe_allow_html=True)
    
    fps_val.metric("FPS", "0.0")
    latency_val.metric("LATENCY", "0.0 ms")
    cpu_val.metric("CPU", "0.0 %")
    ram_val.metric("RAM", "0.0 %")
    
    speed_val.metric("SPEED", "0.0 km/h")
    heading_val.metric("HEADING", "STANDBY")
    dist_to_hazard.metric("HAZARD RANGE", "STANDBY")
    proximity_bar_label.empty()
    proximity_bar.empty()
    
    crop_view1.info("Ground system disarmed. Bounding box cropping deactivated.")
    crop_view2.empty()
    
    if st.session_state.pipeline:
        logs = st.session_state.pipeline.db.fetch_logs(limit=8)
        if logs:
            df = pd.DataFrame(logs)
            log_table_placeholder.dataframe(df, use_container_width=True)
