"""Independently aggregate simulated zone-days in results/exposure.csv."""
import csv
from collections import defaultdict

totals = defaultdict(lambda: [0., 0])
with open("results/exposure.csv", encoding="utf8") as source:
    for row in csv.DictReader(source):
        population = int(row["population_count"])
        for group in (row["district_name"], "All sampled cells"):
            total = totals[row["period_start"], group]
            total[0] += float(row["pop_weighted_pm25"]) * population
            total[1] += population
for (day, group), (mass, people) in sorted(totals.items()):
    print(day, group, people, f"{mass/people:.3f}")
