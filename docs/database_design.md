# Database Design
## BharatADAS (Offline Local Storage)

BharatADAS uses a lightweight SQLite database (`bharatadas.db`) to store:
1. **Offline Map Checkpoints**: Road geometry/signs coordinates for geographic lookup fallbacks.
2. **System Detection Logs**: Relational logs for reporting.

---

### 1. Database Schema

```mermaid
erDiagram
    OFFLINE_CHECKPOINTS {
        INTEGER id PK
        REAL latitude
        REAL longitude
        VARCHAR road_info
        INTEGER speed_limit
        BOOLEAN is_school_zone
        BOOLEAN is_railway_crossing
        BOOLEAN is_hospital
        BOOLEAN is_curve
    }
    DETECTION_LOGS {
        INTEGER id PK
        VARCHAR timestamp
        VARCHAR detected_sign
        REAL confidence
        REAL latitude
        REAL longitude
        VARCHAR ocr_result
        VARCHAR source
    }
```

#### A. Table: `offline_checkpoints`
Stores location-specific warnings. If the vehicle is close to one of these coordinates, the system speaks the warnings as a fallback.

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique record ID |
| `latitude` | REAL | NOT NULL | Latitude (Decimal Degrees) |
| `longitude` | REAL | NOT NULL | Longitude (Decimal Degrees) |
| `road_info` | TEXT | | Human-readable road location name |
| `speed_limit` | INTEGER | DEFAULT 0 | Speed limit of the stretch |
| `is_school_zone` | INTEGER | DEFAULT 0 (Boolean) | True if near a school zone |
| `is_railway_crossing` | INTEGER | DEFAULT 0 (Boolean) | True if near a railway line |
| `is_hospital` | INTEGER | DEFAULT 0 (Boolean) | True if near a hospital |
| `is_curve` | INTEGER | DEFAULT 0 (Boolean) | True if near a dangerous sharp curve |

*Index*: A composite index on `(latitude, longitude)` speeds up geographic window queries.
```sql
CREATE INDEX idx_coordinates ON offline_checkpoints(latitude, longitude);
```

#### B. Table: `detection_logs`
Saves historical records for driver reviews, logs, or analytics.

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique log ID |
| `timestamp` | TEXT | DEFAULT CURRENT_TIMESTAMP | Date and time of detection |
| `detected_sign` | TEXT | | YOLO Class name (e.g. `SPEED LIMIT`) |
| `confidence` | REAL | | YOLO confidence value (0.0 to 1.0) |
| `latitude` | REAL | | GPS vehicle latitude at logging time |
| `longitude` | REAL | | GPS vehicle longitude at logging time |
| `ocr_result` | TEXT | | Extracted text from PaddleOCR |
| `source` | TEXT | | Detection source: `Camera` or `Offline Map` |

---

### 2. Spatial Query Logic

Since SQLite does not include standard GIS capabilities natively on edge machines, distance checking uses the **Haversine Formula** calculated inside Python, or a **Bounding Box Search Filter** in SQL followed by a Python refinement.

#### Bounding Box Search Filter:
To search for nodes within a radius $R$ of a position (latitude $\phi$, longitude $\lambda$), we compute a bounding box of size $\Delta\phi$ and $\Delta\lambda$:
$$\Delta\phi = \frac{R}{111.045 \text{ km}}$$
$$\Delta\lambda = \frac{R}{111.045 \text{ km} \times \cos(\phi)}$$

The SQL query retrieves points inside this box:
```sql
SELECT * FROM offline_checkpoints 
WHERE latitude BETWEEN :min_lat AND :max_lat
  AND longitude BETWEEN :min_lon AND :max_lon;
```
Python computes the precise distance for these candidate nodes using the Haversine formula:
$$d = 2r \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta\lambda}{2}\right)}\right)$$
Where $r = 6371$ km.
This approach executes in sub-millisecond times on a Raspberry Pi.
