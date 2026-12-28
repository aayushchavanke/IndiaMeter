import json
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from app.main import SessionLocal, Indicator, Source

HERE = Path(__file__).resolve()
ROOT = next((p for p in [HERE.parents[2], HERE.parents[1]] if (p / "config").exists()), HERE.parents[2])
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
    db.commit()
    print(f"Registry loaded: {len(registry)} indicators, {len(sources)} sources. No observations were fabricated.")
finally:
    db.close()
