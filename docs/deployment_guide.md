# Raspberry Pi 4 Deployment Guide
## BharatADAS (Edge Setup and Execution)

This guide documents the installation, hardware routing, and daemon configurations required to deploy the BharatADAS system on a Raspberry Pi 4 Model B (4GB or 8GB RAM).

---

### 1. OS Installation
- Download and flash **Raspberry Pi OS (64-bit) Bookworm** (Desktop or Lite) onto a high-speed 32GB Class 10 SD card.
- Ensure the operating system is updated:
  ```bash
  sudo apt update && sudo apt upgrade -y
  ```

---

### 2. Hardware Setup

```text
       +---------------------------------------------+
       |               Raspberry Pi 4                |
       |                                             |
       |  [ USB Port 1 ] ------------> USB Camera    |
       |  [ USB Port 2 ] ------------> USB Speaker   |
       |                                             |
       |  [ GPIO Pin Header ]                        |
       |     Pin 4  (5V)   ----------> GPS VCC       |
       |     Pin 6  (GND)  ----------> GPS GND       |
       |     Pin 8  (TXD)  ----------> GPS RXD       |
       |     Pin 10 (RXD)  ----------> GPS TXD       |
       +---------------------------------------------+
```

---

### 3. Subsystem Configurations

#### A. GPS Interface (`gpsd`)
The Neo-6M module communicates via the Pi's hardware serial port (`/dev/ttyAMA0` or `/dev/serial0`).
1. Enable serial interface:
   ```bash
   sudo raspi-config
   # Navigate to: Interface Options -> Serial Port
   # - Disable login shell over serial (Select NO)
   # - Enable serial port hardware (Select YES)
   ```
2. Install GPSD utilities:
   ```bash
   sudo apt install gpsd gpsd-clients -y
   ```
3. Edit `/etc/default/gpsd` to listen on your port:
   ```text
   START_DAEMON="true"
   USBAUTO="false"
   DEVICES="/dev/ttyAMA0"
   GPSD_OPTIONS="-F /var/run/gpsd.sock"
   ```
4. Start the service:
   ```bash
   sudo systemctl enable gpsd --now
   ```

#### B. Camera (`libcamera`)
- Raspberry Pi Bookworm uses the `libcamera` stack. Ensure legacy camera modes are disabled if using a standard USB camera (standard UVC webcams operate out-of-the-box via OpenCV `/dev/video0`).

#### C. Speaker Config (TTS output)
If using the 3.5mm jack or HDMI audio, force the audio output route:
```bash
sudo raspi-config
# System Options -> Audio -> Choose headphone jack or HDMI
```
Verify audio playback:
```bash
aplay /usr/share/sounds/alsa/Front_Center.wav
```

---

### 4. Software Setup & Autostart
1. Clone the project and install requirements:
   ```bash
   git clone <repo-url> BharatADAS
   cd BharatADAS
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Setup systemd service for headless autoboot:
   Create `/etc/systemd/system/bharatadas.service`:
   ```ini
   [Unit]
   Description=BharatADAS Streamlit Application
   After=network.target gpsd.service

   [Service]
   Type=simple
   User=pi
   WorkingDirectory=/home/pi/BharatADAS
   ExecStart=/home/pi/BharatADAS/venv/bin/streamlit run main.py --server.port 8501
   Restart=on-failure

   [Install]
   WantedBy=multi-user.target
   ```
3. Enable service:
   ```bash
   sudo systemctl enable bharatadas.service --now
   ```
