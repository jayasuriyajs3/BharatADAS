import pytest
from maps.offline_maps import OfflineMapManager

def test_haversine_distance():
    # Coordinates of Bengaluru Majestic vs Vidhana Soudha (~3 km apart)
    lat1, lon1 = 12.9784, 77.5694
    lat2, lon2 = 12.9796, 77.5908
    
    dist = OfflineMapManager.haversine_distance(lat1, lon1, lat2, lon2)
    
    # Distance should be approximately 2300 - 2500 meters
    assert 2000 < dist < 2600

def test_find_nearest_marker_hits(seeded_db):
    manager = OfflineMapManager(db_manager=seeded_db)
    
    # Vehicle location extremely close to seeded checkpoint 1 (12.9716, 77.5946)
    # Target is ~15 meters away
    v_lat, v_lon = 12.9715, 77.5947
    
    marker = manager.find_nearest_marker(v_lat, v_lon, max_distance_meters=50.0)
    
    assert marker is not None
    assert marker['speed_limit'] == 60
    assert marker['is_school_zone'] == 0
    assert marker['road_info'] == 'Test Speed limit zone'
    assert 'distance' in marker

def test_find_nearest_marker_misses(seeded_db):
    manager = OfflineMapManager(db_manager=seeded_db)
    
    # Vehicle location far away from any checkpoints (e.g. standard lookup limit of 50m exceeded)
    v_lat, v_lon = 12.9800, 77.6000
    
    marker = manager.find_nearest_marker(v_lat, v_lon, max_distance_meters=50.0)
    
    assert marker is None
