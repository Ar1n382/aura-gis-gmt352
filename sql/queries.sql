SET search_path = aura_w3, public;
SET TIME ZONE 'Europe/Istanbul';
-- Q1. Which sampled districts have the greatest population-weighted exposure?
SELECT period_start AS day,district_name,sum(population_count) AS residents,
 round((sum(pop_weighted_pm25*population_count)/sum(population_count))::numeric,3) AS pm25_ug_m3
FROM district_zone JOIN sdg_exposure_metric USING(zone_id)
GROUP BY 1,2 ORDER BY 1,4 DESC;
\copy (SELECT zone_id,district_name,population_count,period_start,pop_weighted_pm25 FROM district_zone JOIN sdg_exposure_metric USING(zone_id) ORDER BY period_start,zone_id) TO 'results/exposure.csv' CSV HEADER

-- Q2. Where is the fixed reference network sparse?
SELECT district_name,count(*) AS cells,
 count(*) FILTER(WHERE NOT EXISTS (SELECT FROM monitoring_station s WHERE s.station_type='FIXED'
 AND ST_DWithin(ST_Transform(s.geom,32636),ST_Transform(ST_Centroid(z.geom),32636),150))) AS outside_150m
FROM district_zone z GROUP BY 1 ORDER BY 3 DESC,1;

-- Q3. Which roads show the highest corrected mobile means? Rank segments, not street names.
SELECT segment_id,road_name,district_name,round(length_m::numeric,1) AS metres,
 round(avg(pm25_corr)::numeric,2) AS pm25
FROM air_quality_reading JOIN monitoring_station USING(station_id)
JOIN road_segment USING(segment_id) JOIN district_zone USING(zone_id)
WHERE station_type='MOBILE' AND ST_DWithin(air_quality_reading.geom,road_segment.geom,1e-9)
GROUP BY segment_id,road_name,district_name,length_m ORDER BY 5 DESC,1 LIMIT 10;

-- Q4. Where do mapped building fragments occupy the largest area?
SELECT zone_id,district_name,round((100*ST_Area(ST_Transform(ST_Union(b.geom),32636))
 / (area_km2*1e6))::numeric,2) AS footprint_pct
FROM district_zone z JOIN urban_barrier b USING(zone_id)
WHERE ST_Intersects(z.geom,b.geom) GROUP BY zone_id,district_name,area_km2
ORDER BY 3 DESC,1 LIMIT 10;

-- Q5. Which open flags are close enough for reference checks?
SELECT a.zone_id,issued_at::date AS review_date,s.station_id AS reference_id,
 round(ST_Distance(ST_Transform(z.geom,32636),ST_Transform(s.geom,32636))::numeric,1) AS metres
FROM health_alert a JOIN district_zone z USING(zone_id)
JOIN monitoring_station s ON station_type='FIXED' AND is_active AND
 ST_DWithin(ST_Transform(z.geom,32636),ST_Transform(s.geom,32636),100)
WHERE NOT is_resolved AND severity_level='HIGH' ORDER BY 4,1,2,3 LIMIT 10;

-- Q6. How much does the humidity rule change mobile values inside each sample?
SELECT district_name,count(*) AS humid_samples,round(avg(pm25_raw-pm25_corr)::numeric,2) AS mean_reduction
FROM air_quality_reading r JOIN monitoring_station USING(station_id)
JOIN road_segment USING(segment_id) JOIN district_zone z USING(zone_id)
WHERE station_type='MOBILE' AND rel_humidity>85 AND ST_Covers(z.geom,r.geom)
GROUP BY 1 ORDER BY 3 DESC,1;

-- Q7. Map the highest estimated exposure on the second day.
SELECT zone_id,district_name,round(pop_weighted_pm25::numeric,2) AS pm25,
 ST_AsGeoJSON(ST_Centroid(geom),6) AS centre
FROM district_zone JOIN sdg_exposure_metric USING(zone_id)
WHERE period_start='2026-12-21' ORDER BY 3 DESC,1 LIMIT 5;
\copy (SELECT json_build_object('type','FeatureCollection','features',json_agg(ST_AsGeoJSON(f.*)::json ORDER BY zone_id)) FROM (SELECT zone_id,district_name,pop_weighted_pm25 AS simulated_pm25,period_start,ST_ForcePolygonCCW(geom) AS geom FROM district_zone JOIN sdg_exposure_metric USING(zone_id) WHERE period_start='2026-12-21') f) TO 'results/dec21.geojson'
