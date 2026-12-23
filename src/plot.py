"""Optional documentation figure. Run from the repository root with Matplotlib."""
import csv
import json
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Polygon

with open("results/dec21.geojson", encoding="utf8") as f:
    features = json.load(f)["features"]
with open("results/exposure.csv", encoding="utf8") as f:
    rows = list(csv.DictReader(f))

ink = "#143049"
fig, axes = plt.subplots(1, 5, figsize=(13, 5.3))
fig.subplots_adjust(left=.04, right=.96, bottom=.25, top=.77, wspace=.11)
fig.text(.04, .91, "Daily PM₂.₅ across five Ankara sample areas", fontsize=21, weight="bold", color=ink)
fig.text(.04, .848, "SIMULATION   /   21 DEC 2026       •       Each panel shows a separate 0.01° window, north up.", color="#415970", fontsize=11)
colors = ListedColormap(["#266087","#389e9d","#a2cfb8","#f1d891","#e58b54","#b34440"])
norm = BoundaryNorm([5,10,15,20,25,30,35], colors.N)
for ax, name in zip(axes, dict.fromkeys(r["district_name"] for r in rows)):
    sample = [r for r in rows if r["district_name"] == name and r["period_start"] == "2026-12-21"]
    total = sum(int(r["population_count"]) for r in sample)
    mean = sum(int(r["population_count"])*float(r["pop_weighted_pm25"]) for r in sample)/total
    for feature in features:
        props = feature["properties"]
        if props["district_name"] == name:
            ax.add_patch(Polygon(feature["geometry"]["coordinates"][0],
                                 fc=colors(norm(props["simulated_pm25"])), ec="white", lw=.65))
    ax.autoscale_view()
    ax.margins(0)
    ax.set_aspect(1.305)
    ax.set_axis_off()
    ax.set_title(name, color=ink, weight="bold", fontsize=13, pad=9)
    ax.text(.5,-.095,f"{mean:.2f} µg/m³",ha="center",transform=ax.transAxes,color=ink,weight="bold",fontsize=12)
fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=colors), cax=fig.add_axes([.042,.112,.32,.029]),orientation="horizontal")
fig.text(.39,.115,"Cell estimate (µg/m³)   •   White gaps indicate excluded cells.",color=ink,fontsize=11)
fig.text(.04,.025,"Values below panels are population-weighted means. Simulated sensors and residents. Road and building data © OpenStreetMap contributors.",fontsize=9,color="#415970")
fig.savefig("docs/sample_areas.png",dpi=130)
