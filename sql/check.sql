DO $$
DECLARE tbl text; n bigint;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['district_zone','road_segment','urban_barrier','monitoring_station',
 'air_quality_reading','health_alert','sdg_exposure_metric'] LOOP
   EXECUTE format('SELECT count(*) FROM aura_w3.%I',tbl) INTO n;
   RAISE NOTICE '%: %',tbl,n;
   IF n<200 THEN RAISE EXCEPTION 'Insufficient rows: %',tbl; END IF;
 END LOOP;
 IF EXISTS (SELECT FROM air_quality_reading r JOIN road_segment s USING(segment_id)
   WHERE NOT ST_DWithin(r.geom,s.geom,1e-9)) THEN RAISE EXCEPTION 'Off-road sample'; END IF;
 IF EXISTS (SELECT FROM monitoring_station s LEFT JOIN air_quality_reading USING(station_id)
   GROUP BY s.station_id HAVING count(reading_id)<>CASE WHEN station_type='FIXED' THEN 48 ELSE 288 END)
 THEN RAISE EXCEPTION 'Incomplete station'; END IF;
 IF EXISTS (SELECT FROM district_zone LEFT JOIN sdg_exposure_metric USING(zone_id)
   GROUP BY zone_id HAVING count(metric_id)<>2) THEN RAISE EXCEPTION 'Missing daily result'; END IF;
 IF EXISTS (SELECT FROM sdg_exposure_metric m FULL JOIN health_alert a
   ON a.zone_id=m.zone_id AND a.issued_at=m.period_end+1
   WHERE (pop_weighted_pm25>15) IS DISTINCT FROM (alert_id IS NOT NULL))
 THEN RAISE EXCEPTION 'Alert mismatch'; END IF;
END $$;
