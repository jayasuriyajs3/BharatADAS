import time
import logging

try:
    import serial
except ImportError:
    serial = None

class GPSReceiver:
    def __init__(self, port: str, baudrate: int = 9600, timeout: float = 1.0, use_mock: bool = True, mock_route: list[dict] = None):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.use_mock = use_mock
        self.mock_route = mock_route or []
        self.mock_index = 0
        self.serial_conn = None
        self.last_mock_time = time.time()

        if not self.use_mock:
            self._connect_hardware()

    def _connect_hardware(self):
        if serial is None:
            logging.warning("serial package not found. Falling back to mock GPS.")
            self.use_mock = True
            return

        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout
            )
            logging.info(f"Connected to GPS hardware serial port {self.port}")
        except Exception as e:
            logging.warning(f"Failed to connect to GPS serial {self.port}: {e}. Falling back to mock GPS.")
            self.use_mock = True

    def get_location(self) -> dict:
        """
        Retrieves current location data. Returns:
        {
            'latitude': float,
            'longitude': float,
            'heading': str,
            'source': 'Hardware' | 'Simulation',
            'status': 'Active' | 'No Signal'
        }
        """
        if self.use_mock:
            return self._get_mock_location()
        else:
            return self._get_hardware_location()

    def _get_mock_location(self) -> dict:
        if not self.mock_route:
            return {
                'latitude': 13.0135,
                'longitude': 77.5678,
                'heading': 'North',
                'source': 'Simulation',
                'status': 'Active'
            }

        # Advance along the route every 4 seconds to simulate moving vehicle
        current_time = time.time()
        if current_time - self.last_mock_time > 4.0:
            self.mock_index = (self.mock_index + 1) % len(self.mock_route)
            self.last_mock_time = current_time

        point = self.mock_route[self.mock_index]
        return {
            'latitude': float(point['latitude']),
            'longitude': float(point['longitude']),
            'heading': point.get('heading', 'North'),
            'source': 'Simulation',
            'status': 'Active'
        }

    def _get_hardware_location(self) -> dict:
        if not self.serial_conn:
            return self._get_mock_location()

        try:
            # Read line from serial GPS receiver
            if self.serial_conn.in_waiting > 0:
                line = self.serial_conn.readline().decode('ascii', errors='ignore')
                if line.startswith('$GPRMC') or line.startswith('$GPGGA'):
                    data = self._parse_nmea(line)
                    if data:
                        return data
        except Exception as e:
            logging.error(f"Error reading hardware GPS serial: {e}")
        
        # In case hardware fails or sends unparseable line, return last state or mock
        return {
            'latitude': 13.0135,
            'longitude': 77.5678,
            'heading': 'North',
            'source': 'Hardware-SimFallback',
            'status': 'No Signal'
        }

    def _parse_nmea(self, sentence: str) -> dict:
        """
        Parses basic GPRMC NMEA sentence. Example:
        $GPRMC,081836,A,3751.65,N,02224.00,E,000.0,360.0,130998,011.3,E*62
        """
        parts = sentence.split(',')
        if parts[0] == '$GPRMC':
            if len(parts) > 6 and parts[2] == 'A':  # Status 'A' means active/valid
                try:
                    # Parse Latitude
                    raw_lat = parts[3]
                    lat_dir = parts[4]
                    lat_deg = float(raw_lat[:2])
                    lat_min = float(raw_lat[2:])
                    latitude = lat_deg + (lat_min / 60.0)
                    if lat_dir == 'S':
                        latitude = -latitude

                    # Parse Longitude
                    raw_lon = parts[5]
                    lon_dir = parts[6]
                    lon_deg = float(raw_lon[:3])
                    lon_min = float(raw_lon[3:])
                    longitude = lon_deg + (lon_min / 60.0)
                    if lon_dir == 'W':
                        longitude = -longitude

                    return {
                        'latitude': latitude,
                        'longitude': longitude,
                        'heading': 'Unknown',
                        'source': 'Hardware',
                        'status': 'Active'
                    }
                except ValueError:
                    pass
        return None

    def close(self):
        if self.serial_conn:
            try:
                self.serial_conn.close()
            except Exception:
                pass
