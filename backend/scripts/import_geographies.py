import csv
import json
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from app.main import SessionLocal, Geography

if len(sys.argv) != 2:
    raise SystemExit("Usage: python scripts/import_geographies.py path/to/geographies.csv")
required={"code","name","level"}
db=SessionLocal()
try:
    with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise SystemExit("CSV requires code,name,level; optional parent_code,boundary_version,geometry_json")
        for row in reader:
            existing=db.scalar(select(Geography).where(Geography.code==row["code"]))
            values={"name":row["name"],"level":row["level"],"parent_code":row.get("parent_code") or None,"boundary_version":row.get("boundary_version") or None,"geometry":json.loads(row["geometry_json"]) if row.get("geometry_json") else None}
            if existing:
                for k,v in values.items(): setattr(existing,k,v)
            else: db.add(Geography(code=row["code"],**values))
    db.commit()
    print("Geography registry imported. Check codes, hierarchy and boundary vintage before publishing.")
finally:
    db.close()
