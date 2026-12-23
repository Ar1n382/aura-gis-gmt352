"""Emit a self-contained script for the pgAdmin Query Tool from the repository root."""
import csv
from pathlib import Path


def literal(value):
    return "'" + value.replace("'", "''") + "'" if value else "NULL"


def emit(filename):
    for line in Path("sql", filename).read_text(encoding="utf8").splitlines():
        if line.startswith(r"\ir "):
            emit(line.split()[1])
        elif line.startswith(r"\copy ") and " FROM '" in line:
            table = line.split()[1]
            with open(line.split("'")[1], encoding="utf8", newline="") as source:
                rows = csv.reader(source)
                next(rows)
                print("INSERT INTO", table, "VALUES")
                print(",\n".join("(" + ",".join(map(literal, row)) + ")" for row in rows) + ";")
        elif not line.startswith("\\"):
            print(line)


if __name__ == "__main__":
    print("-- AURA-GIS W3 demo. Replaces the seven demo tables in aura_w3.")
    print("-- OSM geometry © OpenStreetMap contributors, https://www.openstreetmap.org/copyright (ODbL 1.0)")
    print("-- All readings and populations are simulated.")
    emit("run.sql")
