CREATE TEMP TABLE cells(id int, district text, wkt text) ON COMMIT DROP;
CREATE TEMP TABLE ways(zone_id int, osm bigint, kind text, name text, wkt text) ON COMMIT DROP;
\copy cells FROM 'data/zones.csv' CSV HEADER
\copy ways FROM 'data/ways.csv' CSV HEADER
INSERT INTO district_zone
SELECT id,district,50+id*71%450,0.08+(id*13%25)/100.,ST_GeomFromText(wkt,4326) FROM cells;
INSERT INTO road_segment(zone_id,osm_way_id,road_name,road_class,traffic_tier,geom)
SELECT zone_id,osm,name,kind,CASE WHEN kind IN ('primary','secondary') THEN 3
 WHEN kind='tertiary' THEN 2 ELSE 1 END,ST_GeomFromText(wkt,4326)
FROM ways WHERE wkt LIKE 'LINESTRING%' ORDER BY zone_id,osm,wkt;
INSERT INTO urban_barrier(zone_id,osm_way_id,building_height_m,land_use_type,geom)
SELECT zone_id,osm,3*(2+osm%9),kind,ST_GeomFromText(wkt,4326)
FROM ways WHERE wkt LIKE 'POLYGON%' ORDER BY zone_id,osm,wkt;
ANALYZE urban_barrier;

-- One simulated shuttle per cell on its longest segment. Add fixed references.
CREATE TEMP TABLE platforms ON COMMIT DROP AS
WITH routes AS (
 SELECT DISTINCT ON(zone_id) zone_id,segment_id,geom FROM road_segment
 ORDER BY zone_id,length_m DESC,segment_id
)
SELECT zone_id AS id, segment_id,geom,false AS fixed,zone_id*17%365 AS age_days FROM routes
UNION ALL
SELECT 1000+zone_id,segment_id,geom,true,30 FROM routes WHERE zone_id%10=0;
INSERT INTO monitoring_station
SELECT id,CASE WHEN fixed THEN 'FIXED' ELSE 'MOBILE' END,
 CASE WHEN fixed THEN 'SIM-REF' ELSE 'SIM-LCS' END,date '2026-12-20'-age_days,
 1.0/(1+age_days/365.),ST_LineInterpolatePoint(geom,0.5),true FROM platforms;

-- Two complete local days. Synthetic optical bias correction only for mobile sensors.
WITH samples AS (
 SELECT p.*, t, 50+(id*11+t*7)%49 AS rh,
 7+(id%100)/6.0+traffic_tier*2+4*sin(t*pi()/72)+3*(t/144)+id%3 AS raw
 FROM platforms p JOIN road_segment USING(segment_id)
 CROSS JOIN LATERAL generate_series(0,287,CASE WHEN fixed THEN 6 ELSE 1 END) t
)
INSERT INTO air_quality_reading(station_id,segment_id,recorded_at,pm25_raw,pm25_corr,
 pm10,rel_humidity,temperature_c,geom)
SELECT id,segment_id,timestamptz '2026-12-20 00:00+03'+t*interval '10 minutes',raw,
 CASE WHEN fixed THEN raw ELSE raw/(1+0.02*greatest(rh-85,0)) END,
 raw*1.45,rh,4-5*cos(t*pi()/72),
 ST_LineInterpolatePoint(geom,CASE WHEN fixed THEN 0.5 ELSE 0.5+0.4*sin(t*pi()/3) END)
FROM samples ORDER BY id,t;
