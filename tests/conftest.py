import os
import sys
import tempfile
import pytest

# Add parent workspace directory to Python system path to resolve imports correctly during pytest runs
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.database import DatabaseManager

@pytest.fixture
def temp_db():
    """
    Creates an isolated temporary SQLite database for unit tests.
    """
    fd, temp_db_path = tempfile.mkstemp(suffix=".db")
    db_manager = DatabaseManager(db_path=temp_db_path)
    
    yield db_manager
    
    # Cleanup and close database files
    os.close(fd)
    try:
        os.remove(temp_db_path)
    except OSError:
        pass

@pytest.fixture
def seeded_db(temp_db):
    """
    Seeds the temporary test database with warning checkpoints.
    """
    test_locations = [
        {
            'latitude': 12.9716,
            'longitude': 77.5946,
            'road_info': 'Test Speed limit zone',
            'speed_limit': 60,
            'is_school_zone': False,
            'is_railway_crossing': False,
            'is_hospital': False,
            'is_curve': False
        },
        {
            'latitude': 12.9720,
            'longitude': 77.5950,
            'road_info': 'Test School zone',
            'speed_limit': 20,
            'is_school_zone': True,
            'is_railway_crossing': False,
            'is_hospital': False,
            'is_curve': False
        }
    ]
    temp_db.seed_checkpoints(test_locations)
    return temp_db
