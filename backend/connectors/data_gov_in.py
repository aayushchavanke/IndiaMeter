"""Download a data.gov.in resource as an immutable raw snapshot.

Required environment variable: DATA_GOV_IN_API_KEY
Usage:
  DATA_GOV_IN_API_KEY=... python backend/connectors/data_gov_in.py RESOURCE_UUID --max-pages 20

The OGD portal has dataset-specific schemas, resource IDs, terms and update cadences.
This generic connector intentionally does not guess how a column maps to an IndiaMeter
indicator or geography. Review the saved fields and create an explicit mapping before
normalizing records into observations.
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "raw" / "data_gov_in"
load_dotenv(ROOT / "backend" / ".env")

def fetch(url: str):
    req = Request(url, headers={"User-Agent": "IndiaMeter/0.1 open data connector", "Accept": "application/json"})
    with urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resource_id")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=10)
    parser.add_argument("--filters", default="", help="Optional JSON object of exact provider field/value filters")
    args = parser.parse_args()
    key = os.getenv("DATA_GOV_IN_API_KEY")
    if not key:
        raise SystemExit("DATA_GOV_IN_API_KEY is missing. Add it to backend/.env; never commit the key.")
    if not 1 <= args.limit <= 1000 or args.max_pages < 1:
        parser.error("Use --limit 1..1000 and --max-pages >= 1")
    try:
        filters = json.loads(args.filters) if args.filters else {}
    except json.JSONDecodeError as exc:
        parser.error(f"--filters must be valid JSON: {exc}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    pages, records, offset = [], [], 0
    for _ in range(args.max_pages):
        params = {"api-key": key, "format": "json", "offset": offset, "limit": args.limit}
        for field, value in filters.items():
            params[f"filters[{field}]"] = value
        url = f"https://api.data.gov.in/resource/{args.resource_id}?{urlencode(params)}"
        payload = fetch(url)
        pages.append({"offset": offset, "payload": payload})
        batch = payload.get("records", []) if isinstance(payload, dict) else []
        records.extend(batch)
        total = int(payload.get("total", len(records))) if isinstance(payload, dict) else len(records)
        if not batch or len(records) >= total:
            break
        offset += len(batch)
    snapshot = {
        "provider": "Open Government Data Platform India",
        "resource_id": args.resource_id,
        "retrieved_at_utc": stamp,
        "filter_fields": list(filters.keys()),
        "record_count": len(records),
        "records": records,
        "page_metadata": [{"offset": p["offset"], "count": len(p["payload"].get("records", [])), "total": p["payload"].get("total"), "fields": p["payload"].get("fields")} for p in pages],
        "normalization_status": "raw_unmapped",
        "note": "Review resource licence, field definitions, geography codes, units and period before mapping to IndiaMeter."
    }
    path = OUT_DIR / f"{args.resource_id}_{stamp}.json"
    path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"snapshot": str(path.relative_to(ROOT)), "records": len(records), "pages": len(pages), "normalization_status": "raw_unmapped"}, indent=2))

if __name__ == "__main__":
    main()
