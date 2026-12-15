# AURA-GIS: Urban Air Quality & SDG 11.6.2 Exposure Monitoring System

**Course:** GMT 352 — Geographical Information Systems (Hacettepe University, Department of Geomatics Engineering)  
**Instructor:** Dr. Berk Anbaroğlu  
**Student / Group:** [Arın / 2230674038]

## Project Overview
**AURA-GIS** is a geospatial engineering system designed to monitor urban particulate matter (PM2.5 and PM10) by fusing sparse fixed air quality reference stations with low-cost mobile sensors mounted on municipal transit vehicles, urban building barriers, and residential population grids.

### UN SDG Linkage
- **Primary Goal:** SDG 11 — *Sustainable Cities and Communities* (Target 11.6)
- **Indicator:** **SDG 11.6.2** — *Annual mean levels of fine particulate matter (e.g. PM2.5 and PM10) in cities (population weighted)*
- **Secondary Linkages:** SDG 3 (Target 3.9 / Indicator 3.9.1) & SDG 13 (Climate Action)

### Scopus Reference
Chiesa, S., Di Pietro, A., Pollino, M., & Taraglio, S. (2022). *Urban Air Pollutant Monitoring through a Low-Cost Mobile Device Connected to a Smart Road*. **ISPRS International Journal of Geo-Information**, 11(2), 132. https://doi.org/10.3390/ijgi11020132

## Repository Structure
```text
aura-gis-gmt352/
├── README.md
├── docs/
│   ├── GMT352_W1_W2_Report.pdf
│   └── W1_W2_Requirements_and_Design.md
├── diagrams/
│   ├── 01_er_diagram.svg
│   ├── 02_use_case_diagram.svg
│   ├── 03_class_diagram.svg
│   └── 04_sequence_diagram.svg
├── sql/        # (W3) PostGIS DDL, >=200 rows/table, >=5 spatial queries
├── data/       # (W3) Real-life Ankara & OSM datasets
└── src/        # (W3) Python ETL & SDG 11.6.2 calculation scripts
```

## Milestone Progress
- [x] **8 December (W1):** GitHub repo active, UN SDGs investigated, problem definition & legal/ethical aspects identified, Requirements ready – I.
- [x] **15 December (W2):** Requirements ready – II, ER diagram (7 entities) & 3 UML design diagrams (Use-Case, Class, Sequence) ready.
- [ ] **22 December (W3):** PostGIS database realization (>= 200 rows/table), real-life dataset integration, and >= 5 spatial queries.
- [ ] **27 December 23:59 (F):** Final report (max 10 pages) uploaded to *hadi*.

## Design Diagrams
- [Entity-Relationship (ER) Diagram](diagrams/01_er_diagram.svg)
- [Use-Case Diagram](diagrams/02_use_case_diagram.svg)
- [Class Diagram](diagrams/03_class_diagram.svg)
- [Sequence Diagram](diagrams/04_sequence_diagram.svg)
