"""Synchronize India's OGD catalogue and rank useful resources for IndiaMeter.

The upstream datagovindia package synchronizes the OGD /lists metadata endpoint into
SQLite. It does not download all dataset observations. This script searches the local
catalogue and emits a review shortlist; data ingestion remains a separate step.
"""
from __future__ import annotations
import argparse, json, os, re, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from datagovindia import DataGovIndia

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data"/"catalogue"
DB=OUT/"datagovindia.sqlite"
load_dotenv(ROOT/"backend"/".env")

DOMAINS={
 "population_demographics":["population","demographic","birth rate","death rate","census","sex ratio","age group","urban population","rural population"],
 "health_nutrition":["health","hospital","doctor","medical","maternal","infant mortality","immunization","immunisation","nutrition","anaemia","anemia","stunting","wasting","malnutrition","phc","primary health centre"],
 "education":["education","school","udise","literacy","enrolment","enrollment","dropout","higher education","student","teacher"],
 "economy_income":["gsdp","gdp","per capita income","state domestic product","income","employment","unemployment","labour","labor","wages","industrial production"],
 "poverty_living":["poverty","consumption expenditure","household expenditure","housing","drinking water","sanitation","electricity access","multidimensional poverty"],
 "environment":["rainfall","air quality","pm2.5","pollution","forest cover","groundwater","water quality","river water","climate","temperature","emissions"],
 "safety_equality":["crime","crimes against women","road accident","accidents","atrocities","gender","violence","safety"],
 "governance_freedom":["election","voter turnout","public expenditure","budget","government expenditure","panchayat","municipal","governance"],
 "infrastructure":["road connectivity","road length","electricity","power supply","internet","broadband","drinking water","railway","transport","urban infrastructure"],
 "agriculture":["agriculture","crop production","yield","irrigation","fertilizer","fertiliser","mandi","market price","livestock"],
 "science_innovation":["research and development","patent","innovation","science","technology","higher education research"]
}
GEO_TERMS=["district","district-wise","district wise","state-wise","state wise","state/ut","state ut","ut-wise","block-wise","village","city-wise","municipal"]
TIME_TERMS=["year-wise","year wise","annual","monthly","quarterly","daily","2024","2023","2022","2021","2020","2019"]

def text_value(v):
 if isinstance(v,list): return " ".join(str(x) for x in v)
 return str(v or "")

def score_record(record):
 title=text_value(record.get("title")).lower()
 desc=text_value(record.get("description")).lower()
 fields=text_value(record.get("fields")).lower()
 orgs=text_value(record.get("orgs")).lower()
 sectors=text_value(record.get("sectors")).lower()
 blob=" ".join([title,desc,fields,orgs,sectors])
 domain_scores={d:sum(3 if term in title else 1 for term in terms if term in blob) for d,terms in DOMAINS.items()}
 domain_scores={k:v for k,v in domain_scores.items() if v}
 score=sum(domain_scores.values())
 geo_hits=[t for t in GEO_TERMS if t in blob]
 time_hits=[t for t in TIME_TERMS if t in blob]
 if geo_hits: score+=3
 if time_hits: score+=2
 if record.get("date_updated"): score+=1
 return score,domain_scores,geo_hits,time_hits

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--sync",action="store_true",help="Synchronize catalogue metadata (may take a few minutes)")
 p.add_argument("--njobs",type=int,default=4)
 p.add_argument("--batch-size",type=int,default=1000)
 p.add_argument("--top",type=int,default=1000)
 p.add_argument("--query",action="append",default=[],help="Extra search phrase; repeatable")
 args=p.parse_args()
 key=os.getenv("DATA_GOV_IN_API_KEY") or os.getenv("DATAGOVINDIA_API_KEY")
 if not key: raise SystemExit("DATA_GOV_IN_API_KEY secret/environment variable is missing.")
 OUT.mkdir(parents=True,exist_ok=True)
 os.environ["DATAGOVINDIA_API_KEY"]=key
 os.environ["DATAGOVINDIA_DB_PATH"]=str(DB)
 client=DataGovIndia(api_key=key,db_path=str(DB))
 if args.sync:
  print("Synchronizing OGD resource metadata. This does not download observation data.")
  client.sync_metadata(batch_size=args.batch_size,njobs=args.njobs)
 if not DB.exists(): raise SystemExit("Catalogue database not found. Run with --sync first.")
 # Search by domain-specific terms using the locally synchronized index.
 records={}
 terms={d:terms for d,terms in DOMAINS.items()}
 for query in args.query:
  terms.setdefault("custom_search",[]).append(query)
 for domain,words in terms.items():
  for word in words:
   try:
    df=client.search(word,search_fields=["title","description","sectors","orgs"])
   except Exception as exc:
    print(f"Search warning for {word!r}: {exc}")
    continue
   for record in df.to_dict(orient="records"):
    rid=str(record.get("resource_id") or record.get("index_name") or "")
    if rid: records[rid]=record
 ranked=[]
 for rid,record in records.items():
  score,domain_scores,geo_hits,time_hits=score_record(record)
  if score<=0: continue
  ranked.append({"resource_id":rid,"title":record.get("title"),"description":record.get("description"),
   "publisher":record.get("orgs"),"organisation_type":record.get("org_type"),"sectors":record.get("sectors"),
   "fields":record.get("fields"),"created":record.get("date_created"),"updated":record.get("date_updated"),
   "relevance_score":score,"domain_matches":domain_scores,"geography_clues":geo_hits,"time_clues":time_hits,
   "review_status":"discovered_not_validated","source_url":f"https://data.gov.in/resource/{rid}"})
 ranked.sort(key=lambda x:(-x["relevance_score"],str(x.get("updated") or "")))
 stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
 result={"source":"data.gov.in OGD catalogue via datagovindia metadata index","retrieved_at_utc":stamp,
  "catalogue_database":str(DB.relative_to(ROOT)),"unique_candidates":len(ranked),"returned":min(args.top,len(ranked)),
  "scoring_note":"Keyword relevance heuristic only. It does not establish accuracy, licence, currentness, geographic granularity or API availability.",
  "resources":ranked[:args.top]}
 path=OUT/f"ogd_shortlist_{stamp}.json"
 path.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
 print(json.dumps({"catalogue_db":str(DB.relative_to(ROOT)),"candidate_count":len(ranked),"shortlist":str(path.relative_to(ROOT)),"status":"discovery_only"},indent=2))
if __name__=="__main__": main()
