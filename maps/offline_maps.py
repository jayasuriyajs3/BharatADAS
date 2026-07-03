import math
from database.database import DatabaseManager

class OfflineMapManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculates the great-circle distance between two points in meters.
        """
        R = 6371000.0  # Earth's radius in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (math.sin(delta_phi / 2.0) ** 2 +
             math.cos(phi1) * math.cos(phi2) *
             math.sin(delta_lambda / 2.0) ** 2)
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return R * c

    def find_nearest_marker(self, lat: float, lon: float, max_distance_meters: float = 50.0) -> dict:
        """
        Queries checkpoints near the coordinates and returns the closest one if within radius.
        """
        # Create a bounding box filter corresponding to roughly 100 meters
        # 1 degree lat is ~111,045 meters.
        lat_offset = max_distance_meters / 111045.0
        # 1 degree lon is ~111,045 * cos(lat) meters.
        lon_offset = max_distance_meters / (111045.0 * math.cos(math.radians(lat)))

        min_lat = lat - lat_offset
        max_lat = lat + lat_offset
        min_lon = lon - lon_offset
        max_lon = lon + lon_offset

        closest_marker = None
        min_dist = float('inf')

        with self.db_manager.get_connection() as conn:
            conn.row_factory = sqlite3_row_factory if hasattr(conn, 'row_factory') else None
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, latitude, longitude, road_info, speed_limit,
                       is_school_zone, is_railway_crossing, is_hospital, is_curve
                FROM offline_checkpoints
                WHERE latitude BETWEEN ? AND ?
                  AND longitude BETWEEN ? AND ?
            """, (min_lat, max_lat, min_lon, max_lon))
            
            rows = cursor.fetchall()
            for row in rows:
                # Support dictionary row or tuple
                if isinstance(row, dict):
                    m_lat = row['latitude']
                    m_lon = row['longitude']
                else:
                    m_lat = row[1]
                    m_lon = row[2]

                dist = self.haversine_distance(lat, lon, m_lat, m_lon)
                if dist < min_dist and dist <= max_distance_meters:
                    min_dist = dist
                    if isinstance(row, dict):
                        closest_marker = dict(row)
                    else:
                        closest_marker = {
                            'id': row[0],
                            'latitude': row[1],
                            'longitude': row[2],
                            'road_info': row[3],
                            'speed_limit': row[4],
                            'is_school_zone': row[5],
                            'is_railway_crossing': row[6],
                            'is_hospital': row[7],
                            'is_curve': row[8]
                        }
                    closest_marker['distance'] = dist

        return closest_marker

# Custom row factory helper to enable keys query
def sqlite3_row_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d
