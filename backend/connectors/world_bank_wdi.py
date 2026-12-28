"""Fetch India national observations from the keyless World Bank Indicators API v2.

Usage:
  python backend/connectors/world_bank_wdi.py --start 2000 --end 2025
  python backend/connectors/world_bank_wdi.py --indicators NY.GNP.PCAP.PP.CD,SP.DYN.LE00.IN

Writes immutable raw JSON snapshots and a normalized observations CSV.
All rows are marked source_estimate and are intended for draft review, never auto-publication.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "world_bank"
OUT_DIR = ROOT / "data" / "processed"

# Only national India series are mapped here. Do not copy these values to states/districts.
SERIES = {
    "NY.GNP.PCAP.PP.CD": ("GNI_PC_PPP", "Current international dollars; PPP"),
    "SP.DYN.LE00.IN": ("LIFE_EXP", "Years"),
    "SP.POP.TOTL": ("POP_TOTAL", "Persons"),
    "SH.DYN.MORT": ("U5MR", "Deaths per 1,000 live births"),
    "NY.GDP.PCAP.PP.CD": ("GDP_PC_PPP", "Current international dollars; PPP"),
    "EN.ATM.PM25.MC.M3": ("PM25_EXPOSURE", "Micrograms per cubic metre"),
    "SL.TLF.CACT.FE.ZS": ("FEMALE_LFPR_WDI", "Percent"),
    "SE.ADT.LITR.ZS": ("LITERACY_WDI", "Percent"),
    "SH.STA.STNT.ZS": ("STUNTING_U5", "Percent"),
    "SH.STA.WAST.ZS": ("WASTING_U5", "Percent"),
}

def get_json(url: str):
    request = Request(url, headers={"User-Agent": "IndiaMeter/0.1 (open research data project)", "Accept": "application/json"})
    with urlopen(request, timeout=75) as response:
        return json.loads(response.read().decode("utf-8"))

def fetch_series(indicator: str, start: int, end: int, attempts: int = 3):
    """Fetch one indicator with bounded retries for transient upstream failures."""
    params = urlencode({"format": "json", "per_page": 20000, "date": f"{start}:{end}"})
    url = f"https://api.worldbank.org/v2/country/IND/indicator/{indicator}?{params}"
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            payload = get_json(url)
            if not isinstance(payload, list) or len(payload) < 2:
                raise RuntimeError(f"Unexpected World Bank response for {indicator}: {payload!r}")
            return url, payload
        except Exception as exc:
            last_error = exc
            if attempt < attempts:
                delay = 2 ** attempt
                print(f"{indicator}: attempt {attempt}/{attempts} failed ({exc}); retrying in {delay}s")
                time.sleep(delay)
    raise RuntimeError(f"{indicator} failed after {attempts} attempts: {last_error}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=2000)
    parser.add_argument("--end", type=int, default=datetime.now(timezone.utc).year)
    parser.add_argument("--indicators", default=",".join(SERIES))
    parser.add_argument("--sleep", type=float, default=0.15)
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("--start must be <= --end")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    rows = []
    errors = []
    for code in [x.strip() for x in args.indicators.split(",") if x.strip()]:
        if code not in SERIES:
            errors.append({"indicator": code, "error": "No reviewed IndiaMeter indicator mapping exists"})
            continue
        target_code, unit = SERIES[code]
        try:
            url, payload = fetch_series(code, args.start, args.end)
            (RAW_DIR / f"{stamp}_{code.replace('.', '_')}.json").write_text(json.dumps({"request_url": url, "retrieved_at": stamp, "payload": payload}, ensure_ascii=False, indent=2), encoding="utf-8")
            for item in payload[1] or []:
                value = item.get("value")
                if value is None:
                    continue
                rows.append({
                    "indicator_code": target_code,
                    "geography_code": "IND",
                    "period": str(item.get("date")),
                    "value": value,
                    "source_code": "WB_WDI",
                    "estimate_type": "source_estimate",
                    "caveats": f"World Bank WDI series {code}; unit={unit}; national India estimate only. Preserve source metadata and series vintage; not a state/district estimate."
                })
            print(f"{code}: {sum(1 for r in rows if r['indicator_code'] == target_code)} non-null observations")
        except Exception as exc:
            errors.append({"indicator": code, "error": str(exc)})
        time.sleep(max(args.sleep, 0))
    output = OUT_DIR / f"world_bank_india_{stamp}.csv"
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["indicator_code","geography_code","period","value","source_code","estimate_type","caveats"])
        writer.writeheader()
        writer.writerows(rows)
    retrieval_status = "complete" if not errors else ("partial" if rows else "failed")
    report = {"retrieved_at_utc": stamp, "country": "India", "country_code": "IND", "row_count": len(rows), "errors": errors, "retrieval_status": retrieval_status, "output_csv": str(output.relative_to(ROOT)), "publication_status": "draft_only"}
    report_path = OUT_DIR / f"world_bank_india_{stamp}.manifest.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if errors and rows:
        print("WARNING: Some indicators failed; usable observations were retained and the manifest records the failures.")
    if not rows:
        raise SystemExit("No usable World Bank observations were retrieved; see the manifest for errors.")

if __name__ == "__main__":
    main()
