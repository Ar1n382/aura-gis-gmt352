-- Equal time support before mixing hourly and ten-minute sensors.
CREATE TEMP TABLE daily ON COMMIT DROP AS
SELECT station_id,recorded_at::date AS day,avg(pm25_corr) AS pm
FROM air_quality_reading GROUP BY 1,2;

-- Reuse the same paths for both days. Station midpoint represents the shuttle route.
CREATE TEMP TABLE paths ON COMMIT DROP AS
WITH pairs AS (
 SELECT z.zone_id,s.station_id,s.reliability_weight,ST_MakeLine(c,s.geom) AS ray
 FROM district_zone z CROSS JOIN LATERAL ST_Centroid(z.geom) AS c
 JOIN monitoring_station s ON s.is_active AND
 ST_DWithin(ST_Transform(c,32636),ST_Transform(s.geom,32636),150)
)
SELECT zone_id,station_id,reliability_weight/greatest(10,ST_Length(ST_Transform(ray,32636)))^2
 / CASE WHEN EXISTS(SELECT FROM urban_barrier b WHERE ST_Intersects(b.geom,ray))
 THEN 2 ELSE 1 END AS weight FROM pairs;

WITH estimates AS (
 SELECT zone_id,day,sum(pm*weight)/sum(weight) AS pm
 FROM paths JOIN daily USING(station_id) GROUP BY 1,2
)
INSERT INTO sdg_exposure_metric(zone_id,period_start,period_end,pop_weighted_pm25,who_exceedance_days)
SELECT zone_id,day,day,pm,(pm>15)::int FROM estimates ORDER BY day,zone_id;

-- Link to the final local sample for traceability. The daily estimate drives the flag.
INSERT INTO health_alert(zone_id,reading_id,severity_level,issued_at,advisory_msg)
SELECT m.zone_id,r.reading_id,CASE WHEN pop_weighted_pm25>25 THEN 'HIGH' ELSE 'REVIEW' END,
 period_end+1,'Simulation only. Verify the daily estimate against reference data.'
FROM sdg_exposure_metric m
JOIN LATERAL (
 SELECT reading_id FROM air_quality_reading
 WHERE station_id=m.zone_id AND recorded_at>=period_start AND recorded_at<period_end+1
 ORDER BY recorded_at DESC LIMIT 1
) r ON true WHERE who_exceedance_days=1 ORDER BY period_start,zone_id;
