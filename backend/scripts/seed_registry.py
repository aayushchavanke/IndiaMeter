import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from app.main import SessionLocal, Indicator, Source, Geography

HERE = Path(__file__).resolve()
ROOT = next((p for p in [HERE.parents[2], HERE.parents[1]] if (p / "config").exists()), HERE.parents[2])
load_dotenv(ROOT / "backend" / ".env")
db = SessionLocal()
try:
    registry = json.loads((ROOT / "config/indicators.json").read_text())
    for item in registry:
        if not db.scalar(select(Indicator).where(Indicator.code == item["code"])):
            db.add(Indicator(**item))
    sources = json.loads((ROOT / "config/sources.json").read_text())
    for item in sources:
        if not db.scalar(select(Source).where(Source.code == item["code"])):
            db.add(Source(**item))
    if not db.scalar(select(Geography).where(Geography.code == "IND")):
        db.add(Geography(code="IND", name="India", level="country", boundary_version="ISO 3166-1 alpha-3 / WB country code"))
    db.commit()
    print(f"Registry loaded: {len(registry)} indicators, {len(sources)} sources, and the national India geography. No observations were fabricated.")
finally:
    db.close()
