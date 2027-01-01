from __future__ import annotations

import csv
import io
import json
import os
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime, date
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import (
    create_engine, String, Float, Date, DateTime, ForeignKey, JSON,
    UniqueConstraint, select, func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./indiameter.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

class Geography(Base):
    __tablename__ = "geographies"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    level: Mapped[str] = mapped_column(String(30), index=True)
    parent_code: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    valid_from: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    valid_to: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    boundary_version: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    geometry: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

class Source(Base):
    __tablename__ = "sources"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    publisher: Mapped[str] = mapped_column(String(200))
    name: Mapped[str] = mapped_column(String(250))
    url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    licence: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    cadence: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)

class Indicator(Base):
    __tablename__ = "indicators"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    version: Mapped[str] = mapped_column(String(30), default="1.0")
    domain: Mapped[str] = mapped_column(String(100), index=True)
    name: Mapped[str] = mapped_column(String(250))
    definition: Mapped[str] = mapped_column(String(3000))
    unit: Mapped[str] = mapped_column(String(100))
    polarity: Mapped[str] = mapped_column(String(30), default="neutral")
    population_universe: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    methodology_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

class Observation(Base):
    __tablename__ = "observations"
    __table_args__ = (UniqueConstraint("indicator_code", "geography_code", "period", "source_code", name="uq_observation_natural_key"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    indicator_code: Mapped[str] = mapped_column(ForeignKey("indicators.code"), index=True)
    geography_code: Mapped[str] = mapped_column(ForeignKey("geographies.code"), index=True)
    source_code: Mapped[str] = mapped_column(ForeignKey("sources.code"), index=True)
    period: Mapped[str] = mapped_column(String(80), index=True)
    value: Mapped[float] = mapped_column(Float)
    numerator: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    denominator: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estimate_type: Mapped[str] = mapped_column(String(30), default="observed")
    status: Mapped[str] = mapped_column(String(30), default="published", index=True)
    uncertainty: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    caveats: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    observation_id: Mapped[int] = mapped_column(ForeignKey("observations.id"), index=True)
    action: Mapped[str] = mapped_column(String(40))
    actor: Mapped[str] = mapped_column(String(120), default="admin")
    notes: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)

app = FastAPI(
    title="IndiaMeter API",
    version="0.2.0",
    description="Evidence-first API for India's development indicators. Published observations must be source-backed."
)
# Always allow the deployed first-party frontend, even if a Render env value
# was entered with a trailing slash or an outdated URL. Keep local development too.
configured_origins = [x.strip().rstrip("/") for x in os.getenv("CORS_ORIGINS", "").split(",") if x.strip()]
origins = list(dict.fromkeys([
    "https://indiameter-web.onrender.com",
    "http://localhost:3000",
    *configured_origins,
]))
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# First-deploy bootstrap: seed only reviewed World Bank national series.
# These are national observations, never copied to state or district geographies.
WB_SERIES = {
    "NY.GNP.PCAP.PP.CD": ("GNI_PC_PPP", "Economy & income", "GNI per capita, PPP", "Current international dollars; PPP"),
    "NY.GDP.PCAP.PP.CD": ("GDP_PC_PPP", "Economy & income", "GDP per capita, PPP", "Current international dollars; PPP"),
    "SP.DYN.LE00.IN": ("LIFE_EXP", "Health & nutrition", "Life expectancy at birth", "Years"),
    "SP.POP.TOTL": ("POP_TOTAL", "Population", "Total population", "Persons"),
    "SH.DYN.MORT": ("U5MR", "Health & nutrition", "Under-five mortality", "Deaths per 1,000 live births"),
    "SL.TLF.CACT.FE.ZS": ("FEMALE_LFPR_WDI", "Economy & income", "Female labour force participation", "Percent"),
    "SE.ADT.LITR.ZS": ("LITERACY_WDI", "Education", "Adult literacy rate", "Percent"),
}
@app.on_event("startup")
def bootstrap_national_world_bank_data():
    db = SessionLocal()
    try:
        if not db.scalar(select(Geography.id).where(Geography.code == "IND")):
            db.add(Geography(code="IND", name="India", level="country", boundary_version="World Bank country code"))
        if not db.scalar(select(Source.id).where(Source.code == "WB_WDI")):
            db.add(Source(code="WB_WDI", publisher="World Bank", name="World Development Indicators", url="https://data.worldbank.org/indicator", licence="World Bank open data terms", cadence="Annual", notes="National India series. Source estimates; not subnational observations."))
        for code, (indicator_code, domain, name, unit) in WB_SERIES.items():
            if not db.scalar(select(Indicator.id).where(Indicator.code == indicator_code)):
                db.add(Indicator(code=indicator_code, version="1.0", domain=domain, name=name,
                    definition=f"World Bank World Development Indicators series {code}. National India estimate.",
                    unit=unit, polarity="neutral", population_universe="India national population"))
        db.commit()
        for wb_code, (indicator_code, domain, name, unit) in WB_SERIES.items():
            url = "https://api.worldbank.org/v2/country/IND/indicator/" + wb_code + "?" + urlencode({"format":"json","per_page":20000,"date":"2000:2026"})
            try:
                req=Request(url,headers={"User-Agent":"IndiaMeter/1.0","Accept":"application/json"})
                with urlopen(req,timeout=18) as response:
                    payload=json.loads(response.read().decode("utf-8"))
                if not isinstance(payload,list) or len(payload)<2 or not isinstance(payload[1],list):
                    continue
                for item in payload[1]:
                    value=item.get("value")
                    if value is None: continue
                    period=str(item.get("date"))
                    exists=db.scalar(select(Observation.id).where(
                        Observation.indicator_code==indicator_code, Observation.geography_code=="IND",
                        Observation.period==period, Observation.source_code=="WB_WDI"))
                    if exists: continue
                    db.add(Observation(indicator_code=indicator_code,geography_code="IND",source_code="WB_WDI",
                        period=period,value=float(value),estimate_type="source_estimate",status="published",
                        caveats=f"World Bank WDI {wb_code}; {unit}; national India source estimate only. Not a state or district estimate. Retrieved during service bootstrap."))
                db.commit()
            except Exception as exc:
                db.rollback()
                print(f"IndiaMeter World Bank bootstrap warning for {wb_code}: {type(exc).__name__}: {exc}")
                time.sleep(1)
    finally:
        db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def row_dict(row: Observation, db: Session):
    ind = db.scalar(select(Indicator).where(Indicator.code == row.indicator_code))
    geo = db.scalar(select(Geography).where(Geography.code == row.geography_code))
    src = db.scalar(select(Source).where(Source.code == row.source_code))
    return {
        "id": row.id, "indicator": {"code": ind.code, "name": ind.name, "domain": ind.domain, "unit": ind.unit},
        "geography": {"code": geo.code, "name": geo.name, "level": geo.level},
        "source": {"code": src.code, "publisher": src.publisher, "name": src.name, "url": src.url},
        "period": row.period, "value": row.value, "estimate_type": row.estimate_type,
        "status": row.status, "uncertainty": row.uncertainty, "caveats": row.caveats,
    }

@app.get("/health")
def health():
    return {"status": "ok", "service": "indiameter-api", "version": app.version}

@app.get("/v1/geographies")
def geographies(level: Optional[str] = None, parent_code: Optional[str] = None, q: Optional[str] = None, db: Session = Depends(get_db)):
    stmt = select(Geography)
    if level: stmt = stmt.where(Geography.level == level)
    if parent_code: stmt = stmt.where(Geography.parent_code == parent_code)
    if q: stmt = stmt.where(Geography.name.ilike(f"%{q}%"))
    rows = db.scalars(stmt.order_by(Geography.name).limit(500)).all()
    return [{"code":x.code,"name":x.name,"level":x.level,"parent_code":x.parent_code,"boundary_version":x.boundary_version} for x in rows]

@app.get("/v1/geographies/geojson")
def geography_geojson(level: str = "district", db: Session = Depends(get_db)):
    rows = db.scalars(select(Geography).where(Geography.level == level, Geography.geometry.is_not(None))).all()
    features = [{"type":"Feature","id":g.code,"geometry":g.geometry,"properties":{"code":g.code,"name":g.name,"level":g.level}} for g in rows]
    return {"type":"FeatureCollection","features":features}

@app.get("/v1/indicators")
def indicators(domain: Optional[str] = None, q: Optional[str] = None, db: Session = Depends(get_db)):
    stmt = select(Indicator)
    if domain: stmt = stmt.where(Indicator.domain.ilike(f"%{domain}%"))
    if q: stmt = stmt.where(Indicator.name.ilike(f"%{q}%"))
    rows = db.scalars(stmt.order_by(Indicator.domain, Indicator.name)).all()
    return [{"code":x.code,"version":x.version,"domain":x.domain,"name":x.name,"definition":x.definition,"unit":x.unit,"polarity":x.polarity,"population_universe":x.population_universe,"methodology_url":x.methodology_url} for x in rows]

@app.get("/v1/sources")
def sources(db: Session = Depends(get_db)):
    rows = db.scalars(select(Source).order_by(Source.publisher, Source.name)).all()
    return [{"code":x.code,"publisher":x.publisher,"name":x.name,"url":x.url,"licence":x.licence,"cadence":x.cadence,"notes":x.notes} for x in rows]

@app.get("/v1/observations")
def observations(indicator_code: Optional[str] = None, geography_code: Optional[str] = None, period: Optional[str] = None, limit: int = Query(500, ge=1, le=5000), db: Session = Depends(get_db)):
    stmt = select(Observation).where(Observation.status == "published")
    if indicator_code: stmt = stmt.where(Observation.indicator_code == indicator_code)
    if geography_code: stmt = stmt.where(Observation.geography_code == geography_code)
    if period: stmt = stmt.where(Observation.period == period)
    rows = db.scalars(stmt.order_by(Observation.period.desc()).limit(limit)).all()
    return [row_dict(x, db) for x in rows]

@app.get("/v1/geographies/{code}/profile")
def geography_profile(code: str, db: Session = Depends(get_db)):
    geo = db.scalar(select(Geography).where(Geography.code == code))
    if not geo: raise HTTPException(404, "Geography not found in the registry")
    rows = db.scalars(select(Observation).where(Observation.geography_code == code, Observation.status == "published").order_by(Observation.period.desc())).all()
    return {"geography":{"code":geo.code,"name":geo.name,"level":geo.level,"parent_code":geo.parent_code},"observation_count":len(rows),"observations":[row_dict(x,db) for x in rows]}

@app.get("/v1/coverage")
def coverage(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(Observation.id)).where(Observation.status == "published")) or 0
    by_domain = db.execute(select(Indicator.domain, func.count(Observation.id)).join(Observation, Observation.indicator_code == Indicator.code).where(Observation.status == "published").group_by(Indicator.domain)).all()
    return {"published_observations":total,"domains":[{"domain":d,"observations":n} for d,n in by_domain],"note":"Coverage is observation-based. It is not a completeness percentage until an expected geography-period denominator is defined."}

@app.get("/v1/compare")
def compare(indicator_code: str, geography_codes: str, db: Session = Depends(get_db)):
    codes = [x.strip() for x in geography_codes.split(",") if x.strip()][:20]
    rows = db.scalars(select(Observation).where(Observation.indicator_code == indicator_code, Observation.geography_code.in_(codes), Observation.status == "published").order_by(Observation.period.desc())).all()
    return [row_dict(x,db) for x in rows]

class SimulationInput(BaseModel):
    components: list[dict] = Field(min_length=1)
    weights: Optional[dict[str, float]] = None
    missing_policy: str = "exclude_and_report"

@app.post("/v1/methodology/simulate")
def methodology_simulate(payload: SimulationInput):
    valid = [x for x in payload.components if isinstance(x.get("value"), (int,float)) and x.get("value") is not None]
    if not valid: raise HTTPException(422, "At least one numeric component is required")
    total_weight = 0.0
    weighted = 0.0
    used = []
    for item in valid:
        key = str(item.get("code", "component"))
        weight = float((payload.weights or {}).get(key, item.get("weight", 1.0)))
        if weight < 0: raise HTTPException(422, "Weights cannot be negative")
        weighted += float(item["value"]) * weight
        total_weight += weight
        used.append({"code":key,"value":item["value"],"weight":weight})
    if total_weight <= 0: raise HTTPException(422, "Sum of included weights must be positive")
    return {"weighted_mean":weighted/total_weight,"components_used":used,"components_missing":len(payload.components)-len(valid),"coverage_fraction":len(valid)/len(payload.components),"warning":"Exploratory calculation only. Inputs must already be on a defensible common scale; this is not an official index."}

@app.get("/v1/research/distribution")
def distribution(indicator_code: str, period: str, level: str = "district", db: Session = Depends(get_db)):
    geos={g.code:g.name for g in db.scalars(select(Geography).where(Geography.level==level)).all()}
    rows=db.scalars(select(Observation).where(Observation.indicator_code==indicator_code,Observation.period==period,Observation.status=="published")).all()
    values=[(r.value,geos[r.geography_code]) for r in rows if r.geography_code in geos]
    values.sort(key=lambda x:x[0])
    if not values: return {"n":0,"message":"No published observations for this indicator, period and geography level."}
    nums=[x[0] for x in values]
    total=sum(nums)
    gini=None
    if len(nums)>1 and total>0:
        n=len(nums); gini=(2*sum((i+1)*v for i,v in enumerate(nums))/(n*total))-((n+1)/n)
    def quantile(p):
        pos=(len(nums)-1)*p; lo=int(pos); hi=min(lo+1,len(nums)-1); frac=pos-lo
        return nums[lo]*(1-frac)+nums[hi]*frac
    return {"n":len(nums),"geographic_unit":level,"period":period,"min":nums[0],"p10":quantile(.1),"median":quantile(.5),"p90":quantile(.9),"max":nums[-1],"gini_unweighted_geographic_distribution":gini,"examples_low":[{"name":n,"value":v} for v,n in values[:5]],"examples_high":[{"name":n,"value":v} for v,n in values[-5:]],"warning":"This describes an unweighted distribution across geographic units, not inequality across individuals or households. Interpret only when units and estimates are comparable."}
@app.get("/v1/relationships")
def relationships(x: str, y: str, level: Optional[str] = None, db: Session = Depends(get_db)):
    from scipy.stats import pearsonr, spearmanr
    xs = db.scalars(select(Observation).where(Observation.indicator_code == x, Observation.status == "published")).all()
    ys = db.scalars(select(Observation).where(Observation.indicator_code == y, Observation.status == "published")).all()
    ymap = {(r.geography_code,r.period):r.value for r in ys}
    pairs = [(r.value,ymap[(r.geography_code,r.period)]) for r in xs if (r.geography_code,r.period) in ymap]
    if level:
        allowed = {g.code for g in db.scalars(select(Geography).where(Geography.level == level)).all()}
        pairs = [(a,b) for r in xs if r.geography_code in allowed and (r.geography_code,r.period) in ymap for a,b in [(r.value,ymap[(r.geography_code,r.period)])]]
    if len(pairs) < 3: return {"n":len(pairs),"pearson_r":None,"spearman_rho":None,"message":"At least three matched published observations are required."}
    a=[p[0] for p in pairs]; b=[p[1] for p in pairs]
    pr=pearsonr(a,b); sr=spearmanr(a,b)
    return {"n":len(pairs),"pearson_r":float(pr.statistic),"pearson_p_value":float(pr.pvalue),"spearman_rho":float(sr.statistic),"warning":"Descriptive association only. Correlation does not establish causality."}

class AskInput(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    geography_code: Optional[str] = None

@app.post("/v1/ask")
def ask(payload: AskInput, db: Session = Depends(get_db)):
    import re
    question = payload.question.lower()
    # Resolve explicit indicator intent before retrieving observations. Do not
    # treat arbitrary query words, years, or substrings as evidence relevance.
    aliases = {
        "GDP_PC_PPP": ["gdp per capita", "gdp", "gross domestic product"],
        "GNI_PC_PPP": ["gni per capita", "gni", "gross national income"],
        "LIFE_EXP": ["life expectancy", "life span", "longevity"],
        "POP_TOTAL": ["population", "total population", "people in india"],
        "U5MR": ["under five mortality", "under-5 mortality", "child mortality"],
        "FEMALE_LFPR_WDI": ["female labour force participation", "female labor force participation", "women labour force", "women labor force"],
        "LITERACY_WDI": ["literacy", "adult literacy", "literacy rate"],
        "STUNTING_U5": ["stunting", "child stunting"],
        "WASTING_U5": ["wasting", "child wasting"],
        "PM25_EXPOSURE": ["pm2.5", "pm 2.5", "air pollution", "particulate matter"],
    }
    indicators = db.scalars(select(Indicator)).all()
    matched_codes = []
    for ind in indicators:
        candidates = aliases.get(ind.code, []) + [ind.name.lower(), ind.code.lower().replace("_", " ")]
        if any(term in question for term in candidates if len(term) > 2):
            matched_codes.append(ind.code)

    domain_aliases = {
        "Education": ["education", "educational", "schooling", "learning"],
        "Health & nutrition": ["health", "nutrition", "healthcare", "medical"],
        "Economy & income": ["economy", "economic", "income", "employment", "jobs", "labour", "labor"],
        "Environment": ["environment", "pollution", "climate", "air quality"],
        "Population": ["population", "demographic", "demographics"],
    }
    matched_domains = [
        domain for domain, terms in domain_aliases.items()
        if any(re.search(r"\b" + re.escape(term) + r"\b", question) for term in terms)
    ]

    # Broad composite questions need an explicit, published composite index.
    broad_terms = ["overall", "overall performance", "development as a whole", "how is india doing", "progress of india"]
    broad_query = any(term in question for term in broad_terms)
    if not matched_codes and not matched_domains:
        return {
            "answer": "I couldn't identify a specific registered indicator or data domain in that question. IndiaMeter does not currently publish a single overall-performance or composite development score, so I won't substitute an unrelated indicator. Try asking about GDP, income, literacy, life expectancy, population, health, education or the environment.",
            "evidence": [],
            "grounding": "No unambiguous indicator intent",
            "warning": "A broad national-performance question requires a defined composite index and methodology. No such published index is currently available in this dataset."
        }

    # Extract explicit year bounds. If only one year is present, constrain to it.
    years = [int(y) for y in re.findall(r"\b(?:19|20)\d{2}\b", question)]
    start_year = min(years) if len(years) >= 2 else (years[0] if years else None)
    end_year = max(years) if len(years) >= 2 else (years[0] if years else None)

    stmt = select(Observation).where(Observation.status == "published")
    if payload.geography_code:
        stmt = stmt.where(Observation.geography_code == payload.geography_code)
    if matched_codes:
        stmt = stmt.where(Observation.indicator_code.in_(matched_codes))
    rows = db.scalars(stmt.order_by(Observation.period.desc()).limit(5000)).all()

    ranked = []
    for obs in rows:
        try:
            year = int(obs.period[:4])
        except (TypeError, ValueError):
            year = None
        if start_year is not None and (year is None or year < start_year or year > end_year):
            continue
        ind = db.scalar(select(Indicator).where(Indicator.code == obs.indicator_code))
        geo = db.scalar(select(Geography).where(Geography.code == obs.geography_code))
        if matched_domains and not matched_codes and ind.domain not in matched_domains:
            continue
        ranked.append((obs, ind, geo))

    if not ranked:
        scope = f" between {start_year} and {end_year}" if start_year is not None and start_year != end_year else (f" in {start_year}" if start_year is not None else "")
        return {
            "answer": f"I found no published observations matching the requested indicator or domain{scope}. Missing records are not zero, and I won't substitute another indicator.",
            "evidence": [],
            "grounding": "No matching published observations",
            "warning": "Try a narrower indicator, geography or period. The current national dataset does not support every year or domain."
        }

    # Sort by indicator, then newest year. Return a bounded, coherent evidence set.
    ranked.sort(key=lambda x: (x[1].name, -(int(x[0].period[:4]) if x[0].period[:4].isdigit() else 0)))
    matches = ranked[:50]
    evidence = []
    for obs, ind, geo in matches:
        src = db.scalar(select(Source).where(Source.code == obs.source_code))
        evidence.append({
            "indicator": ind.name, "domain": ind.domain,
            "geography": geo.name, "geography_code": geo.code,
            "period": obs.period, "value": obs.value, "unit": ind.unit,
            "source": src.name, "publisher": src.publisher, "source_url": src.url,
            "caveats": obs.caveats
        })

    distinct_indicators = sorted({x["indicator"] for x in evidence})
    if len(distinct_indicators) == 1:
        answer = f"IndiaMeter found {len(evidence)} published observation(s) for {distinct_indicators[0]} matching your requested scope. Review the periods, source and caveats in the evidence records."
    else:
        answer = f"IndiaMeter found published observations across {len(distinct_indicators)} matching indicator(s): {', '.join(distinct_indicators)}. These indicators measure different dimensions and should not be combined into an overall score without a defined methodology."
    if broad_query:
        answer += " This is a set of separate indicators, not a single measure of India's overall performance."
    return {
        "answer": answer,
        "evidence": evidence,
        "grounding": "Retrieved from published IndiaMeter observations",
        "warning": "Only matched indicators are shown. Missing years are not interpolated, and no causal or composite-performance claims are inferred."
    }

@app.get("/v1/maps/choropleth")
def choropleth(indicator_code: str, level: str = "district", period: Optional[str] = None, db: Session = Depends(get_db)):
    geos = db.scalars(select(Geography).where(Geography.level == level, Geography.geometry.is_not(None))).all()
    stmt = select(Observation).where(Observation.indicator_code == indicator_code, Observation.status == "published")
    if period: stmt = stmt.where(Observation.period == period)
    rows = db.scalars(stmt.order_by(Observation.period.desc())).all()
    latest = {}
    for obs in rows:
        if obs.geography_code not in latest: latest[obs.geography_code] = obs
    features=[]
    for geo in geos:
        obs=latest.get(geo.code)
        features.append({"type":"Feature","id":geo.code,"geometry":geo.geometry,"properties":{"code":geo.code,"name":geo.name,"value":obs.value if obs else None,"period":obs.period if obs else None,"indicator_code":indicator_code}})
    return {"type":"FeatureCollection","features":features,"metadata":{"indicator_code":indicator_code,"level":level,"period":period,"features":len(features),"note":"Only published observations are joined. Null values represent unavailable data, not zero."}}

class ReviewInput(BaseModel):
    notes: Optional[str] = None

def require_admin(token: Optional[str]):
    expected=os.getenv("INGEST_API_TOKEN")
    if not expected or token != expected: raise HTTPException(401, "Valid X-IndiaMeter-Token required")

@app.get("/v1/admin/observations")
def list_drafts(status: str = "draft", x_indiameter_token: Optional[str] = Header(default=None), db: Session = Depends(get_db)):
    require_admin(x_indiameter_token)
    if status not in {"draft","rejected","published","superseded"}: raise HTTPException(400,"Invalid observation status")
    rows=db.scalars(select(Observation).where(Observation.status==status).order_by(Observation.id).limit(1000)).all()
    return [row_dict(x,db) | {"id":x.id} for x in rows]

@app.post("/v1/admin/observations/{observation_id}/publish")
def publish_observation(observation_id: int, payload: ReviewInput, x_indiameter_token: Optional[str] = Header(default=None), db: Session = Depends(get_db)):
    require_admin(x_indiameter_token)
    obs=db.get(Observation,observation_id)
    if not obs: raise HTTPException(404,"Observation not found")
    if obs.status != "draft": raise HTTPException(409,"Only draft observations can be published")
    obs.status="published"
    db.add(AuditLog(observation_id=obs.id,action="published",actor="admin",notes=payload.notes))
    db.commit()
    return {"id":obs.id,"status":obs.status,"message":"Published observation is now visible in public endpoints."}

@app.post("/v1/admin/observations/{observation_id}/reject")
def reject_observation(observation_id: int, payload: ReviewInput, x_indiameter_token: Optional[str] = Header(default=None), db: Session = Depends(get_db)):
    require_admin(x_indiameter_token)
    obs=db.get(Observation,observation_id)
    if not obs: raise HTTPException(404,"Observation not found")
    if obs.status != "draft": raise HTTPException(409,"Only draft observations can be rejected")
    obs.status="rejected"
    db.add(AuditLog(observation_id=obs.id,action="rejected",actor="admin",notes=payload.notes))
    db.commit()
    return {"id":obs.id,"status":obs.status}
@app.post("/v1/ingest/csv")
async def ingest_csv(file: UploadFile = File(...), x_indiameter_token: Optional[str] = Header(default=None), db: Session = Depends(get_db)):
    expected = os.getenv("INGEST_API_TOKEN")
    if not expected or x_indiameter_token != expected:
        raise HTTPException(401, "Valid X-IndiaMeter-Token required")
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(415, "Upload a CSV file")
    raw = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw))
    required = {"indicator_code","geography_code","period","value","source_code"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        raise HTTPException(422, f"CSV must include: {', '.join(sorted(required))}")
    inserted=0; rejected=[]
    for line,row in enumerate(reader,start=2):
        try:
            with db.begin_nested():
                indicator=db.scalar(select(Indicator).where(Indicator.code==row["indicator_code"].strip()))
                geography=db.scalar(select(Geography).where(Geography.code==row["geography_code"].strip()))
                source=db.scalar(select(Source).where(Source.code==row["source_code"].strip()))
                if not indicator or not geography or not source: raise ValueError("Unknown indicator, geography or source code")
                value=float(row["value"])
                if not row["period"].strip(): raise ValueError("Period is required")
                obs=Observation(indicator_code=indicator.code,geography_code=geography.code,source_code=source.code,period=row["period"].strip(),value=value,estimate_type=(row.get("estimate_type") or "observed").strip(),status="draft",caveats=(row.get("caveats") or "Imported as draft; review before publication.").strip())
                db.add(obs); db.flush()
            inserted+=1
        except Exception as exc:
            rejected.append({"line":line,"reason":str(exc)})
    db.commit()
    return {"inserted_as_draft":inserted,"rejected":rejected,"message":"Imported rows remain draft and are not exposed by public endpoints until reviewed and published."}
