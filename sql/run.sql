\set ON_ERROR_STOP on
BEGIN;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS aura_w3;
SET search_path = aura_w3, public;
SET TIME ZONE 'Europe/Istanbul';
-- Only replace the seven demo tables, atomically.
DROP TABLE IF EXISTS aura_w3.health_alert, aura_w3.sdg_exposure_metric,
 aura_w3.air_quality_reading, aura_w3.monitoring_station, aura_w3.urban_barrier,
 aura_w3.road_segment, aura_w3.district_zone;
\ir schema.sql
\ir load.sql
\ir exposure.sql
\ir check.sql
COMMIT;
\ir queries.sql
