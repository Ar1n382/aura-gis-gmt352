from pathlib import Path
from copy import deepcopy
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.text.paragraph import Paragraph
os.chdir(Path(__file__).resolve().parents[1])
d=Document('04_Uretim/Hacettepe_Report_Template.docx')
d.core_properties.title='GMT 352 – AURA-GIS | Urban air quality in Ankara'
d.core_properties.author='Arın Çilingir'
d.core_properties.subject='Population-weighted exposure and station coverage'
d.paragraphs[5].runs[0].text='GMT 352 – AURA-GIS\nUrban air quality in Ankara'
head,body=[deepcopy(p._p) for p in d.paragraphs[6:8]]
for a in d.paragraphs[6:]:a._p.getparent().remove(a._p)
def node(tag,**attrs):
 e=E('w:'+tag)
 for k,v in attrs.items(): e.set(qn('w:'+k),str(v))
 return e
foot=d.sections[0].footer.paragraphs[0]
foot.alignment=2
foot._p.append(node('fldSimple',instr='PAGE'))
def t(text,heading=False,new=False):
 el=deepcopy(head if heading else body)
 d._element.body.insert(-1,el)
 p=Paragraph(el,d._body)
 p.runs[0].text=text
 if new:p.paragraph_format.page_break_before=True;p.paragraph_format.space_before=Pt(0)
 return p
def h(txt):return t(txt,True,True)
def sub(txt):return t(txt,True)
def fig(file,cap,width=15.85):
 p=d.add_paragraph()
 p.alignment=1
 f=p.paragraph_format;f.space_after=Pt(2);f.line_spacing=1;f.keep_with_next=True
 p.add_run().add_picture(file if '/' in file else '02_Haritalar/'+file+'.png',width=Cm(width))
 c=t(cap);c.runs[0].font.size=Pt(9.5);c.paragraph_format.line_spacing=Pt(13)
def table(rows,widths,nums=()):
 tb=d.add_table(rows=0,cols=len(widths));tb.autofit=False
 for col,w in zip(tb.columns,widths):col.width=Cm(w)
 for i,row in enumerate(rows):
  tr=tb.add_row()
  if i==0:tr._tr.get_or_add_trPr().append(node('tblHeader'))
  for j,(cell,txt) in enumerate(zip(tr.cells,row)):
   cell.width=Cm(widths[j])
   cell._tc.get_or_add_tcPr().append(node('shd',fill='193753' if i==0 else ('EDF3F6' if i%2 else 'F8FAFB')))
   p=cell.paragraphs[0];p.alignment=2 if j in nums else 0
   f=p.paragraph_format;f.space_before=Pt(4);f.space_after=Pt(4);f.line_spacing=Pt(14)
   r=p.add_run(txt);r.bold=not i;r.font.name='Inter';r.font.size=Pt(10);r.font.color.rgb=RGBColor.from_string('FFFFFF' if i==0 else '193753')
def ref(txt,url):
 p=t(txt)
 e=E('w:hyperlink');e.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
 r=p.runs[0];r.font.color.rgb=RGBColor.from_string('115C75');r.underline=True
 e.append(r._r);p._p.append(e)
def code(s):
 p=t(s);p.runs[0].font.name='Courier New';p.runs[0].font.size=Pt(9.5);p.paragraph_format.line_spacing=Pt(13)
 p._p.get_or_add_pPr().append(node('shd',fill='EEF4F6'))
sub('1. Introduction')
t('Where should a city place its air quality monitors? A station can describe conditions at one location, while residents live along streets with different traffic and building patterns. AURA-GIS tests how a planner could combine fixed stations with mobile sensors and identify gaps in coverage.')
t('I used real roads and buildings from five Ankara sample areas to simulate two days of monitoring. Only 108 of 474 cell centres fell within 150 m of a fixed station. Moving the same 50 stations to alternative sites increased that count to 377.')
sub('Connection to SDG 11.6.2')
t('The UN indicator weights annual particulate concentrations by population [1]. I applied the weighting step to daily PM2.5 estimates to test how the distribution of residents affects the result. The two-day simulation cannot establish Ankara’s annual exposure.')

h('2. Study design and users')
t('The model covers five small urban areas, the roads within them, nearby buildings, monitoring platforms and the people assigned to each grid cell. The main decision is where a planner should investigate a gap in the fixed network before interpreting a high mobile reading.')
sub('Evidence from mobile monitoring')
t('Chiesa et al. (2022) collected data with a vehicle in Rome and simulated ten vehicles with sensors of different ages [2]. The paper appeared in a journal covered by Scopus from its first issue [3]. Its most useful idea for this project was to retain the source of each observation when combining measurements.')
t('I therefore stored the station type and calibration date with each platform. The Ankara experiment uses its own distance, humidity and building rules. Their numerical values are assumptions that a field study would need to test.')
sub('Who uses the system?')
fig('02_use_case_diagram','Figure 1. Use cases from the system design. The prototype delivers database queries and file exports. The WebGIS and notification services are proposed interfaces.')
t('The fleet operator supplies observations. The GIS engineer checks locations and calibration records. Planners compare coverage and exposure, while the health authority reviews flagged estimates. Residents and researchers would receive aggregated maps without access to vehicle histories.')

h('3. Geographic inputs and sampling')
t('I extracted road lines and closed building outlines from OpenStreetMap on 22 December 2026 [4]. Each 0.01° × 0.01° window contains a grid of 100 cells. Clipping features to cell boundaries lets the database assign every retained road and building fragment to one cell.')
fig('Ankara','Figure 2. Locations of the five windows and a closer view of Çankaya. Triangles mark simulated fixed sites. Dots mark mobile route midpoints. Map data © OpenStreetMap contributors, ODbL 1.0. WGS 84 / UTM zone 36N.')
sub('Which cells enter the analysis?')
t('Of 500 candidate cells, 474 contained a retained road fragment. The other 26 had no eligible route for a mobile sensor. This rule can exclude residents away from mapped roads. District names identify windows and do not imply full administrative coverage.')
t('Road names, road classes and outlines come from the map. Population, vulnerability, building height, traffic tier, weather and sensor observations are simulated or assigned by rules. A source way can cross several cells, so fragment counts exceed the number of distinct source features.')
sub('Coordinate systems')
t('PostGIS stores longitude and latitude in EPSG:4326. For areas, distances and coverage, it projects the geometry into EPSG:32636. The accompanying QGIS project uses that same metric coordinate system.')

h('4. Relational database')
t('Seven tables connect the location of each reading to its source and the daily estimate used for review. The road segment links a reading to a grid cell. The station key identifies the instrument that produced the observation.')
fig('01_er_diagram','Figure 3. Entity–relationship model. The interpolation routine tests buildings against the line between a cell centre and a sensor. It evaluates this spatial relationship at query time.')
table([['Table','Rows','Purpose'],['DISTRICT_ZONE','474','Cell geometry and residents'],['ROAD_SEGMENT','1,548','Clipped road lines'],['URBAN_BARRIER','4,923','Clipped building footprints'],['MONITORING_STATION','524','Platform and calibration date'],['AIR_QUALITY_READING','138,912','Point, time and measurements'],['SDG_EXPOSURE_METRIC','948','One estimate per cell and day'],['HEALTH_ALERT','787','Flags linked to local readings']],[5.6,2.2,8],[1])
sub('Integrity checks')
t('Each station can report only once per timestamp. Foreign keys reject unknown stations and road segments. Before committing, the load checks row counts, points on roads, two estimates per cell and agreement between flags and daily estimates. All seven tables exceeded 200 rows.')

h('5. From sensor to database')
fig('03_class_diagram','Figure 4. The class design separates measurement, spatial estimation and reporting. The database represents both station subclasses in one table using station_type.',14.5)
t('Each simulated platform travels on its cell’s longest road fragment. A live system would need to match uncertain GPS points to roads.')

sub('Timing and review')
fig('04_sequence_diagram','Figure 5. Proposed ten-minute data flow. In the implemented batch workflow, the daily estimate triggers review after the local day closes.',14.5)
t('The 474 mobile sensors supply 136,512 readings and 50 fixed sites supply 2,400 over two days. Averaging each station by day prevents a ten-minute sensor from receiving six times the influence of an hourly reference. The daily estimate drives the flag. Its link to the last local reading supports review.')

h('6. Estimating population exposure')
sub('Humidity and calibration')
t('For a mobile observation above 85% relative humidity, I divided raw PM2.5 by 1 + 0.02 × (RH − 85), with RH expressed as a percentage. A reading of 22 µg/m³ at 90% becomes 20 µg/m³. Fixed readings and mobile observations at lower humidity retain their raw values.')
t('Each station receives a reliability factor of 1 / (1 + a / 365), where a is the number of days since calibration at the start of the simulation. A year-old calibration therefore gives half the weight of a fresh one.')
sub('Distance and building effects')
t('For each cell centre I selected stations within 150 m, using the road midpoint to represent a mobile route. The following PostGIS predicate applies the search radius in metres.')
code('ST_DWithin(ST_Transform(ST_Centroid(z.geom), 32636),\n           ST_Transform(s.geom, 32636), 150)')
t('I divided the reliability factor by squared distance, with a minimum distance of 10 m to avoid extreme weights. If the connecting line intersects a building, the weight is halved once. I then divided the sum of weighted station means by the sum of their weights. The result is a cell estimate Cᵢ. Building height and wind do not enter this calculation.')
sub('Population weighting across cells')
t('For cell population Pᵢ, the sample mean is Σ(Cᵢ × Pᵢ) / ΣPᵢ. For example, if 100 residents live at 10 µg/m³ and 300 at 20 µg/m³, the weighted mean is 17.5 µg/m³. Equal weighting of the two cells would give 15 µg/m³.')
t('The database field pop_weighted_pm25 stores the cell estimate. Query 1 applies population weights across cells for each sample window and day.')
code('SELECT period_start, district_name,\n       SUM(pop_weighted_pm25 * population_count)\n       / SUM(population_count) AS pm25\nFROM district_zone JOIN sdg_exposure_metric USING (zone_id)\nGROUP BY period_start, district_name;')

h('7. Seven database queries')
t('The queries address three decisions. Where is the network sparse? Which measurements merit technical review? How does the exposure estimate vary across the five sample areas? The accompanying sql/queries.sql file contains the complete statements in the order shown below.')
table([['ID','Question and operation','Result from the simulation'],['Q1','Group daily cell estimates by sample area and weight by population.','Altındağ had the highest weighted mean on both days, reaching 22.628 µg/m³ on 21 December.'],['Q2','Find cell centres without a fixed station within 150 m using ST_DWithin.','366 centres lacked a nearby fixed site. Yenimahalle accounted for 77 of them.'],['Q3','Check mobile locations against roads and rank segment means.','Segment 318 on Atatürk Bulvarı ranked first at 31.45 µg/m³. The value represents one segment.'],['Q4','Combine overlapping footprints with ST_Union and measure their area.','Mapped footprints covered 97.58% of cell 70. The geometry warrants inspection before use.'],['Q5','Find fixed references within 100 m of a high-flagged polygon.','Station 1070 lies inside cell 70. The point-to-polygon distance is zero.'],['Q6','Select humid mobile readings inside cells using ST_Covers.','Mean corrections ranged from 2.39 to 2.62 µg/m³ across the five windows.'],['Q7','Export the five highest cell centres with ST_AsGeoJSON.','Cell 95 in the Çankaya sample ranked first on 21 December at 32.65 µg/m³.']],[1.1,6.6,8.1])
sub('Reading a flag in context')
t('Cell 70 illustrates why the queries work best together. Q4 identifies unusually high building coverage. Q5 identifies a reference inside that cell. An analyst could inspect the footprint geometry and compare mobile and fixed readings before drawing conclusions about that location.')
t('The modular SQL workflow and the single-file pgAdmin version returned identical outputs in separate PostgreSQL 18 databases. A Python calculation using the exported cell estimates reproduced all ten area means to three decimal places.')

h('8. Daily PM2.5 results')
t('Across 130,571 simulated residents, population-weighted PM2.5 rose from 18.816 to 21.728 µg/m³. The generator adds 3 µg/m³ to raw PM2.5 on the second day. This planned change explains most of the increase.')
fig('../docs/sample_areas.png','Figure 6. Each panel shows a separate sample window. The repeated gradient reflects the use of location-dependent station IDs to generate readings. White cells had no eligible road.')
table([['Sample area','Cells','Residents','20 Dec','21 Dec'],['Altındağ','85','23,124','19.715','22.628'],['Çankaya','96','27,337','18.944','21.852'],['Keçiören','98','26,650','18.652','21.563'],['Yenimahalle','97','26,722','18.555','21.467'],['Mamak','98','26,738','18.334','21.247'],['All cells','474','130,571','18.816','21.728']],[4.2,2.2,3.4,3,3],[1,2,3,4])
t('The last two columns give population-weighted means in µg/m³. Equal cell weights gave 18.790 and 21.701 µg/m³. In this simulation, weighting by residents changed either daily mean by less than 0.03 µg/m³.')
sub('Interpreting the 787 flags')
t('The model flagged 358 cells on day one and 429 on day two above 15 µg/m³. The WHO 24-hour guideline uses this value with a 99th-percentile convention [5]. Two days cannot establish compliance. The additional HIGH category above 25 µg/m³ is a project rule. A cell can be flagged twice.')

h('9. Could the same 50 sites cover more cells?')
t('The original rule placed a fixed sensor in each retained cell whose ID was a multiple of ten. Because a grid row has ten cells, these sites cluster along one edge. A count of ten fixed sites per window therefore conceals a large coverage gap.')
sub('A placement experiment')
t('I treated the 474 route midpoints as candidate sites. At each step I selected the midpoint that brought the most previously uncovered cell centres within 150 m. I repeated the selection until 50 sites had been chosen. Both layouts use the same distance test and the same 474 centres.')
fig('Coverage','Figure 7. Çankaya detail, north up. Both panels use the same grid. The diagrams show coverage of cell centres, with each dot representing a fixed site.',14.0)
table([['Layout','Covered','Outside 150 m','Coverage'],['Original','108','366','22.8%'],['Alternative','377','97','79.5%']],[4.8,3.4,4.3,3.3],[1,2,3])
sub('What the comparison supports')
t('The alternative reaches 269 additional centres. Changing the original search radius from 150 to 200 m still leaves 325 centres outside coverage. In this example, the placement rule matters more than that increase in radius.')
t('The alternative favours cell counts over population and ignores site feasibility. The exposure analysis retains the original layout.')

h('10. Conclusions and safeguards')
t('The most useful result for a planner is the difference between the two station layouts. A simple change in placement increased the share of nearby cell centres from 22.8% to 79.5% with the same number of instruments. The simulation also shows how a data-generation rule can create a convincing spatial pattern.')
sub('Privacy and equitable coverage')
t('Real vehicle histories could reveal driver movements. Under the purpose, proportionality and retention principles of Türkiye’s Law No. 6698, Article 4 [6], a deployment should define why each field is needed and when to delete it. Operators should restrict access to raw traces, separate vehicle identifiers and publish only aggregated results.')
t('A placement study should include homes away from mapped roads. I would compare the share of residents reached in each area, check candidate sites in the field and test mobile instruments beside fixed references before interpreting daily peaks.')
sub('Towards an annual indicator')
t('An annual assessment would require representative year-round observations, verified population counts and a defined urban boundary. An independent set of reference measurements could test whether the building penalty improves estimates. Until then, the results describe only the simulated windows.')
sub('References and project files')
ref('[1] United Nations Statistics Division. SDG 11.6.2 indicator metadata.','https://unstats.un.org/sdgs/metadata/files/Metadata-11-06-02.pdf')
ref('[2] Chiesa, S., Di Pietro, A., Pollino, M., & Taraglio, S. (2022). Urban Air Pollutant Monitoring through a Low-Cost Mobile Device Connected to a Smart Road. ISPRS International Journal of Geo-Information, 11(2), 132.','https://doi.org/10.3390/ijgi11020132')
ref('[3] ISPRS International Journal of Geo-Information. Journal history and Scopus coverage.','https://www.mdpi.com/journal/ijgi/history')
ref('[4] OpenStreetMap contributors. Ankara road and building data, ODbL 1.0.','https://www.openstreetmap.org/copyright')
ref('[5] World Health Organization (2021). Global air quality guidelines, Table 3.26.','https://www.ncbi.nlm.nih.gov/books/NBK574591/table/ch3.tab26/')
ref('[6] KVKK. General principles in processing of personal data, Article 4.','https://www.kvkk.gov.tr/Icerik/6606/General-Principles-in-Processing-of-Personal-Data')
ref('AURA-GIS repository. Database scripts, input data and query results.','https://github.com/Ar1n382/aura-gis-gmt352/tree/4f4a4a141f9142ede4a8cf008164809f162bf41e')
d.save('01_Rapor/GMT352_Arin_Cilingir_2230674038.docx')
