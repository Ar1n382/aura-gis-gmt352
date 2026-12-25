# AURA-GIS: Urban Air Quality & SDG 11.6.2 Exposure Monitoring System

**Course:** GMT 352 — Geographical Information Systems (Hacettepe University, Department of Geomatics Engineering)  
**Instructor:** Dr. Berk Anbaroğlu  
**Student / ID:** [Arın / 2230674038]

## Final report and QGIS project

[Read the 10-page PDF](final/01_Rapor/GMT352_Arin_Cilingir_2230674038.pdf) · [Download the Word report](final/01_Rapor/GMT352_Arin_Cilingir_2230674038.docx) · [Explore the map files](final/02_Haritalar/) · [Review the coverage data](final/02_Haritalar/Coverage_474.csv)

**Could 50 fixed stations cover more of the same 474 cells?** In the simulation, the original layout placed 108 cell centres (22.8%) within 150 m of a station. Choosing the site that reached the most additional centres at each step increased coverage to 377 (79.5%). This experiment measures proximity to a station. The exposure estimates below still use the original network.

![Coverage of cell centres in the Çankaya window under the original and alternative layouts](final/02_Haritalar/Coverage.png)

To open the maps, download the repository and keep [AURA_Ankara.qgz](final/02_Haritalar/AURA_Ankara.qgz) beside its six GeoJSON files. In QGIS, toggle the fixed stations and alternative sites to compare layouts. The optional OpenStreetMap basemap requires internet access. The local vectors work offline.

The [generation scripts](final/04_Uretim/) use the existing repository data. Run `maps.py` with GeoPandas, Shapely, NumPy, SciPy and Matplotlib to regenerate the coverage comparison. The other scripts use PyQt5 for diagrams, PyQGIS for the six local layers and python-docx for the Word report. Run them in a working copy because they overwrite their outputs.

## Project Overview
**AURA-GIS** is a geospatial engineering system designed to monitor urban particulate matter (PM2.5 and PM10) by fusing sparse fixed air quality reference stations with low-cost mobile sensors mounted on municipal transit vehicles, urban building barriers, and residential population grids.

### UN SDG Linkage
- **Primary Goal:** SDG 11 — *Sustainable Cities and Communities* (Target 11.6)
- **Indicator:** **SDG 11.6.2** — *Annual mean levels of fine particulate matter (e.g. PM2.5 and PM10) in cities (population weighted)*
- **Secondary Linkages:** SDG 3 (Target 3.9 / Indicator 3.9.1) & SDG 13 (Climate Action)

### Scopus Reference
Chiesa, S., Di Pietro, A., Pollino, M., & Taraglio, S. (2022). *Urban Air Pollutant Monitoring through a Low-Cost Mobile Device Connected to a Smart Road*. **ISPRS International Journal of Geo-Information**, 11(2), 132. https://doi.org/10.3390/ijgi11020132

## Week 3 · PostGIS demonstration

[Read the implementation and findings](docs/W3_Database_and_Queries.md) · [View seven SQL queries](sql/queries.sql) · [Inspect the results](results/queries.txt)

The prototype estimates daily PM2.5 exposure in 474 road-containing grid cells across five Ankara sample areas. It combines **real OpenStreetMap roads and building footprints** with **simulated stations, measurements and residents**. The two-day exercise demonstrates population weighting for SDG 11.6.2. An official annual estimate would require representative observations and population data.

![Five separate sample windows with simulated daily PM2.5 estimates and population-weighted means](docs/sample_areas.png)

Roads and buildings © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The simulated pattern partly reflects cell numbering. See [data preparation and limitations](docs/W3_Database_and_Queries.md).

### Reproduce the results

Use PostgreSQL with PostGIS available and a role that can create the extension and schema. The scripts were tested on PostgreSQL 18. Run from the repository root in a dedicated demo database. **Rerunning replaces the seven demo tables in `aura_w3` and overwrites the result files.**

```sh
createdb aura_demo
psql -X -q -d aura_demo -f sql/run.sql > results/queries.txt
python3 src/weighted.py
```

Skip the first command if the demo database already exists. The SQL workflow uses the included CSV files and runs offline. Python is optional for the independent summary.

For **pgAdmin**, use the [bundled SQL file](sql/AURA_W3_pgAdmin.sql) or run `python3 src/bundle.py > AURA_W3_pgAdmin.sql` from the repository root. Open the generated file in Query Tool on a demo database and execute it. This version embeds both CSV inputs and skips file exports. To review individual queries, run the two SET statements in [queries.sql](sql/queries.sql) and the desired SELECT, excluding psql backslash commands.

### Repository guide

| Location | Contents |
|---|---|
| [docs](docs/) | [W1–W2 report](docs/GMT352_W1_W2_Report.pdf), [requirements](docs/W1_W2_Requirements_and_Design.md) and [W3 walkthrough](docs/W3_Database_and_Queries.md) |
| [diagrams](diagrams/) | ER and three UML diagrams |
| [data](data/) | Analysis cells and clipped OSM ways |
| [sql](sql/) | Schema, sample data, spatial estimation, checks and use cases |
| [src](src/) | Optional extraction, pgAdmin export, weighting and plotting scripts |
| [results](results/) | [Daily CSV](results/exposure.csv), [21 December GeoJSON](results/dec21.geojson) and [query output](results/queries.txt) |

## Milestone Progress
- [x] **8 December (W1):** GitHub repo active, UN SDGs investigated, problem definition & legal/ethical aspects identified, Requirements ready – I.
- [x] **15 December (W2):** Requirements ready – II, ER diagram (7 entities) & 3 UML design diagrams (Use-Case, Class, Sequence) ready.
- [x] **22 December (W3):** PostGIS database realization (>= 200 rows/table), real-life dataset integration, and >= 5 spatial queries.
- [x] **Final report:** PDF, Word document and station placement analysis available in this repository.
- [ ] **27 December 23:59 (F):** Final report (max 10 pages) uploaded to *hadi*.

## Design Diagrams
- [Entity-Relationship (ER) Diagram](diagrams/01_er_diagram.svg)
- [Use-Case Diagram](diagrams/02_use_case_diagram.svg)
- [Class Diagram](diagrams/03_class_diagram.svg)
- [Sequence Diagram](diagrams/04_sequence_diagram.svg)
