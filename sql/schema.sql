CREATE TABLE district_zone (
 zone_id integer PRIMARY KEY, district_name text NOT NULL,
 population_count integer NOT NULL CHECK(population_count > 0),
 vulnerable_ratio float NOT NULL CHECK(vulnerable_ratio BETWEEN 0 AND 1),
 geom geometry(Polygon,4326) NOT NULL CHECK(ST_IsValid(geom)),
 area_km2 float GENERATED ALWAYS AS (ST_Area(ST_Transform(geom,32636))/1e6) STORED
);
CREATE TABLE road_segment (
 segment_id serial PRIMARY KEY, zone_id integer NOT NULL REFERENCES district_zone,
 osm_way_id bigint NOT NULL, road_name text, road_class text NOT NULL,
 traffic_tier integer NOT NULL CHECK(traffic_tier BETWEEN 1 AND 3),
 geom geometry(LineString,4326) NOT NULL CHECK(ST_Length(geom)>0),
 length_m float GENERATED ALWAYS AS (ST_Length(ST_Transform(geom,32636))) STORED
);
CREATE TABLE urban_barrier (
 barrier_id serial PRIMARY KEY, zone_id integer NOT NULL REFERENCES district_zone,
 osm_way_id bigint NOT NULL, building_height_m float NOT NULL CHECK(building_height_m>0),
 land_use_type text NOT NULL, geom geometry(Polygon,4326) NOT NULL CHECK(ST_IsValid(geom))
);
CREATE TABLE monitoring_station (
 station_id integer PRIMARY KEY, station_type text NOT NULL CHECK(station_type IN ('FIXED','MOBILE')),
 sensor_model text NOT NULL, last_calibrated_at date NOT NULL,
 reliability_weight float NOT NULL CHECK(reliability_weight>0 AND reliability_weight<=1),
 geom geometry(Point,4326) NOT NULL, is_active boolean NOT NULL
);
CREATE TABLE air_quality_reading (
 reading_id bigserial PRIMARY KEY, station_id integer NOT NULL REFERENCES monitoring_station,
 segment_id integer NOT NULL REFERENCES road_segment, recorded_at timestamptz NOT NULL,
 pm25_raw float NOT NULL CHECK(pm25_raw>=0), pm25_corr float NOT NULL CHECK(pm25_corr>=0),
 pm10 float NOT NULL CHECK(pm10>=0), rel_humidity float NOT NULL CHECK(rel_humidity BETWEEN 0 AND 100),
 temperature_c float NOT NULL, geom geometry(Point,4326) NOT NULL,
 UNIQUE(station_id,recorded_at)
);
CREATE TABLE sdg_exposure_metric (
 metric_id serial PRIMARY KEY, zone_id integer NOT NULL REFERENCES district_zone,
 period_start date NOT NULL, period_end date NOT NULL CHECK(period_end>=period_start),
 pop_weighted_pm25 float NOT NULL CHECK(pop_weighted_pm25>=0),
 who_exceedance_days integer NOT NULL CHECK(who_exceedance_days BETWEEN 0 AND period_end-period_start+1),
 UNIQUE(zone_id,period_start,period_end)
);
CREATE TABLE health_alert (
 alert_id serial PRIMARY KEY, zone_id integer NOT NULL REFERENCES district_zone,
 reading_id bigint NOT NULL REFERENCES air_quality_reading,
 severity_level text NOT NULL, issued_at timestamptz NOT NULL,
 advisory_msg text NOT NULL, is_resolved boolean NOT NULL DEFAULT false,
 UNIQUE(zone_id,issued_at)
);
CREATE INDEX ON district_zone USING gist(geom);
CREATE INDEX ON urban_barrier USING gist(geom);
CREATE INDEX ON road_segment USING gist(geom);
CREATE INDEX ON monitoring_station USING gist(geom);
CREATE INDEX ON air_quality_reading USING gist(geom);
CREATE INDEX ON air_quality_reading(segment_id,recorded_at);
