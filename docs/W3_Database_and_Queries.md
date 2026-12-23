# Week 3 · Database implementation and spatial queries

**AURA-GIS · GMT 352 · 22 December 2026**  
[Project overview and installation](../README.md) · [ER diagram](../diagrams/01_er_diagram.svg) · [Full SQL output](../results/queries.txt)

## 1. What the prototype tests

Can a municipal analyst combine hourly reference observations and ten-minute mobile observations without giving the mobile sensors six times the influence simply because they report more often? Can the analyst locate gaps in fixed-station coverage and compare exposure where more people live?

The database answers these questions for two simulated days, 20–21 December 2026, in the Europe/Istanbul time zone. It implements the seven entities designed in Week 2. A single grid cell represents the smallest reporting area. Each cell belongs to one named sample window.

## 2. Geographic data and simulation

On 22 December 2026, five small map extracts were retrieved from the [OpenStreetMap API](https://api.openstreetmap.org/) using the map endpoint with bounding boxes in west, south, east, north order. The names are sample labels. The windows cover only small parts of the districts and were not clipped to administrative boundaries.

| Sample | Bounding box in degrees | Retained cells |
|---|---|---:|
| Çankaya | 32.850, 39.910, 32.860, 39.920 | 96 |
| Yenimahalle | 32.795, 39.963, 32.805, 39.973 | 97 |
| Keçiören | 32.857, 39.985, 32.867, 39.995 | 98 |
| Altındağ | 32.866, 39.945, 32.876, 39.955 | 85 |
| Mamak | 32.904, 39.922, 32.914, 39.932 | 98 |

[extract.py](../src/extract.py) subdivides each window into a 10 × 10 grid and clips selected road lines and valid closed building ways to each cell. It retains fragments with geometry length above 0.00005 degrees and cells containing at least one retained road. This leaves 474 of 500 cells. The extract excludes building relations and may omit complex footprints. A way crossing several cells contributes several fragments with the same source ID.

- **Observed map features** include road geometry, available names, road classes, building outlines, building tags and OSM way IDs. The building tag is a proxy for use.
- **Derived features** include cell boundaries, road lengths, areas and a traffic tier assigned from road class.
- **Simulated attributes** include residents, vulnerability, building height, sensors, calibration dates, weather, PM2.5 and PM10. The database contains no actual passenger traces or EGO fleet observations.

The included [zones.csv](../data/zones.csv) and [ways.csv](../data/ways.csv) are sufficient to reproduce the run. To refresh them, use Shapely 2 and run the following with five OSM XML extracts in the order shown above. Newer map data can change the counts.

```sh
python3 src/extract.py cankaya.osm yenimahalle.osm kecioren.osm altindag.osm mamak.osm
```

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The derived OSM database is provided under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## 3. From the ER diagram to PostGIS

[Schema](../sql/schema.sql) · [Data generation](../sql/load.sql) · [Exposure calculation](../sql/exposure.sql)

| Table | Rows | Role and relationships |
|---|---:|---|
| district_zone | 474 | One analysis polygon with a sample label and population |
| road_segment | 1,548 | Road fragments linked to cells by zone_id |
| urban_barrier | 4,923 | Building fragments linked to cells and tested against sensor paths |
| monitoring_station | 524 | 474 mobile platforms and 50 fixed references |
| air_quality_reading | 138,912 | Time-stamped points linked to a station and a road segment |
| sdg_exposure_metric | 948 | One estimated concentration per cell per day |
| health_alert | 787 | One review flag per qualifying cell-day, linked to a local reading |

PostGIS stores coordinates in EPSG:4326 and transforms geometries to EPSG:32636 for distances and areas. Primary and foreign keys preserve relationships. Unique constraints prevent duplicate station timestamps and duplicate reporting periods per cell. GiST indexes support spatial searches.

Each cell receives a mobile sensor on its longest road fragment. Every tenth cell ID also receives a fixed sensor. The mobile points move along the selected line using ST_LineInterpolatePoint. This simulates positions already on roads. A live system would need to match noisy GPS samples to roads.

Over two days, 474 × 288 mobile observations plus 50 × 48 fixed observations give **138,912 readings**. The generator raises the second day's raw PM2.5 by 3 µg/m³. It also uses the station ID, which depends on cell position. These choices explain much of the day-to-day increase and the repeated north–south pattern.

## 4. From observations to exposure

1. **Correct mobile PM2.5.** Above 85% relative humidity, divide the raw value by `1 + 0.02 × (RH − 85)`. For example, 22 µg/m³ at 90% becomes 20 µg/m³. Fixed values remain unchanged.
2. **Average each station separately by day.** Each station contributes one daily mean, regardless of its reporting interval.
3. **Estimate each cell.** Select active stations within 150 m of the centroid. Represent each mobile route by its midpoint. Give a station weight `[1 / (1 + age_days / 365)] / max(distance_m, 10)²`. Halve that weight once if the path intersects any mapped building. Divide the sum of weighted station means by the sum of weights. The correction and barrier factors are illustrative assumptions without field calibration.
4. **Weight by population.** The field `pop_weighted_pm25` holds the cell estimate Cᵢ. With one population value per cell, weighting across cells happens in Q1. The sample mean is **Σ(Cᵢ × Pᵢ) / ΣPᵢ**. For example, 100 residents at 10 µg/m³ and 300 at 20 µg/m³ give 17.5 µg/m³, compared with an unweighted mean of 15.
5. **Flag cell-days for review.** A daily estimate above 15 µg/m³ creates a review record at the next local midnight. The last local mobile reading provides traceability. Above 25 µg/m³ the prototype uses its own HIGH label. The 15 µg/m³ comparison comes from the [WHO 24-hour PM2.5 guideline](https://www.who.int/teams/environment-climate-change-and-health/air-quality-and-health/health-impacts/types-of-pollutants). This simple flag cannot establish annual compliance or support a public health advisory.

## 5. Seven use cases and initial findings

Read [queries.sql](../sql/queries.sql) alongside [the saved output](../results/queries.txt). Q1 aggregates the spatial estimates. Q2–Q7 use PostGIS functions directly.

| Query | User question | Result in this simulation |
|---|---|---|
| Q1 | Which sample has the highest population-weighted daily mean? | Altındağ leads on both days at 19.715 and 22.628 µg/m³. |
| Q2 | Where might a planner add reference coverage? | 366 of 474 centroids lie more than 150 m from a fixed sensor. Yenimahalle has 77 such cells out of 97. |
| Q3 | Which road segment merits a sensor check? | Segment 318 on Atatürk Bulvarı has the highest corrected mobile mean at 31.45 µg/m³. This value applies to the sampled segment only. |
| Q4 | Where might buildings influence the interpolation? | The union of mapped footprints covers 97.58% of cell 70. Its unusually high coverage warrants a geometry check. |
| Q5 | Which high flags have a nearby fixed station? | Reference 1070 lies inside cell 70, so its distance to the polygon is zero. The query lists up to ten flag–station pairs. |
| Q6 | How much does the humidity adjustment change values? | Among mobile samples above 85% RH, mean reductions range from 2.39 to 2.62 µg/m³ across windows. |
| Q7 | Which cells should a GIS analyst inspect first on 21 December? | Cell 95 ranks first at 32.65 µg/m³. The query returns centroid coordinates for the top five cells. |

![Simulated daily PM2.5 estimates across the five separate sample windows](sample_areas.png)

The fixed sensors follow a regular placement rule. Q2 therefore reveals a weakness of that layout. Comparing alternative placements would be a useful next test. The ranking of actual Ankara districts cannot be inferred from these samples.

| Local day | Simple mean of cells | Population-weighted mean | Flagged cells | HIGH subset |
|---|---:|---:|---:|---:|
| 20 Dec | 18.790 | 18.816 | 358 | 55 |
| 21 Dec | 21.701 | 21.728 | 429 | 135 |

Concentrations are in µg/m³. The same 130,571 simulated residents are counted once per day. Population weighting makes little difference in this generated dataset. The 787 flags count cell-days, so one cell can appear twice.

## 6. Verification and scope

Follow the [README instructions](../README.md) to rebuild the database. [check.sql](../sql/check.sql) stops the transaction if any table has fewer than 200 rows, a point falls off its linked road beyond tolerance, a station has an unexpected reading count, a cell lacks two metrics or a flag disagrees with the daily threshold.

The modular script and the bundled SQL produced identical query output in separate PostgreSQL 18 databases. [weighted.py](../src/weighted.py) reproduced all ten Q1 means to three decimals from [exposure.csv](../results/exposure.csv). It checks the aggregation independently of SQL using the same cell estimates. Open [dec21.geojson](../results/dec21.geojson) in QGIS and style the 474 polygons by `simulated_pm25`. To regenerate the figure with Matplotlib, run `python3 src/plot.py`.

Week 3 covers database realization and analytical queries. Live ingestion, instrument calibration, a deployed WebGIS and operational alerts remain outside this demonstration. Estimating [SDG 11.6.2](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/concentrations-of-fine-particulate-matter-(pm2-5)) would require a representative annual series, validated concentrations and actual population coverage.
