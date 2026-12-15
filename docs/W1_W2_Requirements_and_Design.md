# W1 & W2 Requirements, Legal/Ethical Analysis, and Design Notes

## 1. Mini-World Definition
Metropolitan Ankara urban airshed (Çankaya, Yenimahalle, Keçiören, Altındağ, Mamak), modeling fixed reference stations, mobile EGO transit bus sensors, road segments, building barrier footprints, district population zones, SDG 11.6.2 exposure metrics, and health alerts.

## 2. Legal & Ethical Aspects
- **KVKK (Law No. 6698) & GDPR:** Anonymized vehicle platform IDs; GPS coordinates snapped to `ROAD_SEGMENT` and aggregated in 10-minute bins.
- **HKDYY / EU CAFE & INSPIRE:** Standard CRS (EPSG:4326 / EPSG:32636) and separation of official reference stations vs. indicative low-cost sensors (LCS).
- **Spatial Equity:** Coverage density tracking per `DISTRICT_ZONE` to flag under-sampled neighborhoods.
- **Reliability & Public Harm:** Relative humidity correction (RH > 85%) and calibration-age weighting before issuing health advisories.

## 3. Functional & Non-Functional Requirements
- **FR1:** Ingest fixed hourly station data and 10-minute mobile JSON telemetry.
- **FR2:** Apply RH correction and calibration-age reliability weighting.
- **FR3:** Perform barrier-aware spatial interpolation using `URBAN_BARRIER` footprints.
- **FR4:** Compute population-weighted PM2.5 (`SDG 11.6.2`) per `DISTRICT_ZONE`.
- **FR5:** Trigger `HEALTH_ALERT` records when WHO/national thresholds are exceeded.
- **FR6:** Provide WebGIS filtering and GeoJSON/CSV export.
- **NFR1:** EPSG:4326 storage + EPSG:32636 metric analysis; OGC GeoJSON compliance.
- **NFR2:** KVKK anonymization at ingestion, TLS in transit, RBAC.
- **NFR3:** Process 10-minute telemetry batches (>= 2,000 readings) within 60 seconds.
