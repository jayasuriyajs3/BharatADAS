import pytest
from gps.gps_receiver import GPSReceiver

def test_mock_gps_location():
    mock_route = [
        {'latitude': 13.0, 'longitude': 77.0, 'heading': 'North'},
        {'latitude': 13.1, 'longitude': 77.1, 'heading': 'East'}
    ]
    
    # Force use_mock to True
    receiver = GPSReceiver(port="MOCK", use_mock=True, mock_route=mock_route)
    
    # 1. Initial coordinates should match first route coordinate
    loc1 = receiver.get_location()
    assert loc1['latitude'] == 13.0
    assert loc1['longitude'] == 77.0
    assert loc1['heading'] == 'North'
    assert loc1['source'] == 'Simulation'
    assert loc1['status'] == 'Active'

def test_nmea_sentence_parsing():
    receiver = GPSReceiver(port="MOCK", use_mock=True)
    
    # Standard valid NMEA $GPRMC sentence
    # Format: $GPRMC,UTC,Status(A),Lat,N/S,Lon,E/W,Speed,Heading,Date,...
    sentence = "$GPRMC,081836,A,1301.350,N,07756.780,E,000.0,360.0,030726,,,A*7C"
    parsed = receiver._parse_nmea(sentence)
    
    assert parsed is not None
    # 13 degrees 01.35 minutes = 13 + (1.35 / 60) = 13.0225
    assert pytest.approx(parsed['latitude'], 0.0001) == 13.0225
    # 77 degrees 56.78 minutes = 77 + (56.78 / 60) = 77.9463
    assert pytest.approx(parsed['longitude'], 0.0001) == 77.9463
    assert parsed['status'] == 'Active'
    assert parsed['source'] == 'Hardware'

def test_nmea_parsing_invalid():
    receiver = GPSReceiver(port="MOCK", use_mock=True)
    
    # Status 'V' means Void/Invalid signal
    invalid_sentence = "$GPRMC,081836,V,1301.350,N,07756.780,E,000.0,360.0,030726,,,A*7C"
    assert receiver._parse_nmea(invalid_sentence) is None
    
    # Random corrupted string
    assert receiver._parse_nmea("SOME CORRUPT DATA") is None
