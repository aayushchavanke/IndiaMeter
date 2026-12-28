"""Fetch one Our World in Data Grapher series for India.

Example:
  python backend/connectors/owid_grapher.py life-expectancy --indicator-code LIFE_EXP --value-column "Life expectancy - Sex: all - Age: 0" --unit years

Use the exact value column shown in the CSV header. OWID metadata records the underlying
source and attribution. Check those terms before publishing or redistributing values.
"""
from __future__ import annotations
import argparse, csv, io, json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[2]
RAW=ROOT/"data"/"raw"/"our_world_in_data"
OUT=ROOT/"data"/"processed"

def get(url: str) -> bytes:
    req=Request(url,headers={"User-Agent":"IndiaMeter/0.1 research data connector"})
    with urlopen(req,timeout=60) as response:
        return response.read()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("slug")
    p.add_argument("--indicator-code",required=True)
    p.add_argument("--value-column",required=True)
    p.add_argument("--unit",required=True)
    p.add_argument("--country-code",default="IND")
    args=p.parse_args()
    base="https://ourworldindata.org/grapher/"+args.slug
    csv_bytes=get(base+".csv")
    metadata_bytes=get(base+".metadata.json")
    metadata=json.loads(metadata_bytes.decode("utf-8"))
    text=csv_bytes.decode("utf-8-sig")
    reader=csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or args.value_column not in reader.fieldnames:
        raise SystemExit("Value column not found. Available columns: "+", ".join(reader.fieldnames or []))
    if "Code" not in reader.fieldnames or not ({"Year","Day"} & set(reader.fieldnames)):
        raise SystemExit("Expected OWID CSV columns Code and Year or Day")
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    (RAW/f"{args.slug}_{stamp}.csv").write_bytes(csv_bytes)
    (RAW/f"{args.slug}_{stamp}.metadata.json").write_bytes(metadata_bytes)
    rows=[]
    for row in reader:
        if row.get("Code") != args.country_code or not row.get(args.value_column):
            continue
        try: value=float(row[args.value_column])
        except ValueError: continue
        period=row.get("Year") or row.get("Day")
        rows.append({"indicator_code":args.indicator_code,"geography_code":"IND","period":period,"value":value,"source_code":"OWID_GRAPHER","estimate_type":"source_estimate","caveats":f"OWID Grapher chart '{args.slug}', column '{args.value_column}', unit '{args.unit}'. Inspect accompanying metadata for underlying source, attribution, licence and methodology. India national series only."})
    out=OUT/f"owid_{args.slug}_{stamp}.csv"
    with out.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=["indicator_code","geography_code","period","value","source_code","estimate_type","caveats"])
        writer.writeheader(); writer.writerows(rows)
    print(json.dumps({"slug":args.slug,"rows":len(rows),"output_csv":str(out.relative_to(ROOT)),"raw_metadata":str((RAW/f"{args.slug}_{stamp}.metadata.json").relative_to(ROOT)),"status":"draft_only"},indent=2))

if __name__=="__main__": main()
