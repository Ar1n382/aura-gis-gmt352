"""Clip OSM ways into 10 x 10 cells per sample window. Requires Shapely 2."""
import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from shapely import LineString, Polygon, box, get_parts

SITES = [
    ("Çankaya", "32.85,39.91,32.86,39.92"),
    ("Yenimahalle", "32.795,39.963,32.805,39.973"),
    ("Keçiören", "32.857,39.985,32.867,39.995"),
    ("Altındağ", "32.866,39.945,32.876,39.955"),
    ("Mamak", "32.904,39.922,32.914,39.932"),
]
ROADS = set("primary secondary tertiary residential unclassified living_street service".split())


def features(path):
    root = ET.parse(path).getroot()
    xy = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.findall("node")}
    for way in root.findall("way"):
        tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
        pts = [xy[n.get("ref")] for n in way.findall("nd")]
        if tags.get("highway") in ROADS:
            yield way.get("id"), tags["highway"], tags.get("name"), LineString(pts)
        elif tags.get("building") not in (None, "no") and len(pts) >= 4 and pts[0] == pts[-1]:
            poly = Polygon(pts)
            if poly.is_valid:
                yield way.get("id"), tags["building"], None, poly


def extract(files):
    with open("data/zones.csv", "w", newline="", encoding="utf8") as z, \
         open("data/ways.csv", "w", newline="", encoding="utf8") as w:
        zones, ways = csv.writer(z), csv.writer(w)
        zones.writerow(["zone_id", "district_name", "wkt"])
        ways.writerow(["zone_id", "osm_way_id", "class", "name", "wkt"])
        for site, ((label, bbox), path) in enumerate(zip(SITES, files)):
            x, y, _, _ = map(float, bbox.split(","))
            items = list(features(path))
            for i in range(100):
                a, b = round(x+i%10*.001, 3), round(y+i//10*.001, 3)
                cell = box(a, b, round(a+.001, 3), round(b+.001, 3))
                key = site*100+i+1
                rows = []
                for osm, kind, name, shape in items:
                    if not cell.intersects(shape):
                        continue
                    for part in get_parts(cell.intersection(shape)):
                        if part.geom_type == shape.geom_type and part.length > .00005:
                            rows.append([key, osm, kind, name, part.wkt])
                if any(row[-1].startswith("LINESTRING") for row in rows):
                    zones.writerow([key, label, cell.wkt])
                    ways.writerows(rows)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit("Supply five OSM XML files in SITES order")
    extract([Path(p) for p in sys.argv[1:]])
