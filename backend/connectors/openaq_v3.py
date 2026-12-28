"""Fetch India OpenAQ v3 PM2.5 station metadata and latest readings.

Requires OPENAQ_API_KEY in backend/.env. This connector writes raw snapshots only:
station observations are not automatically district averages and need a dedicated
station/sensor schema, source validation and spatial aggregation method before use.
"""
from __future__ import annotations
import argparse, json, os, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data"/"raw"/"openaq"
load_dotenv(ROOT/"backend"/".env")

def get_json(url: str,key: str):
    req=Request(url,headers={"X-API-Key":key,"Accept":"application/json","User-Agent":"IndiaMeter/0.1"})
    with urlopen(req,timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--max-pages",type=int,default=3)
    p.add_argument("--limit",type=int,default=100)
    p.add_argument("--max-locations",type=int,default=100)
    p.add_argument("--sleep",type=float,default=0.25)
    args=p.parse_args()
    key=os.getenv("OPENAQ_API_KEY")
    if not key: raise SystemExit("OPENAQ_API_KEY is missing. Add it to backend/.env; never commit the key.")
    if not 1<=args.limit<=100 or args.max_pages<1 or args.max_locations<1: p.error("Use limit 1..100, max-pages >=1 and max-locations >=1")
    OUT.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    locations=[]; pages=[]
    for page in range(1,args.max_pages+1):
        params=urlencode({"iso":"IN","parameters_id":2,"limit":args.limit,"page":page})
        payload=get_json("https://api.openaq.org/v3/locations?"+params,key)
        batch=payload.get("results",[])
        locations.extend(batch); pages.append({"page":page,"found":payload.get("meta",{}).get("found"),"count":len(batch)})
        if len(batch)<args.limit: break
        time.sleep(max(args.sleep,0))
    locations=locations[:args.max_locations]
    latest=[]
    for loc in locations:
        try:
            result=get_json(f"https://api.openaq.org/v3/locations/{loc['id']}/latest?limit=100&page=1",key)
            latest.append({"location":loc,"latest":result.get("results",[])})
        except Exception as exc:
            latest.append({"location":loc,"error":str(exc),"latest":[]})
        time.sleep(max(args.sleep,0))
    payload={"provider":"OpenAQ API v3","retrieved_at_utc":stamp,"country":"IN","parameter_id":2,"parameter":"PM2.5","pagination":pages,"locations_requested":len(locations),"locations_with_latest_response":len(latest),"results":latest,"normalization_status":"raw_station_data","warning":"OpenAQ coverage is not exhaustive. Sensor readings are station-level, can be missing or asynchronous, and must not be presented as district means without a defensible spatial/temporal aggregation method."}
    path=OUT/f"india_pm25_{stamp}.json"
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"snapshot":str(path.relative_to(ROOT)),"locations":len(locations),"status":"raw_station_data"},indent=2))

if __name__=="__main__": main()
