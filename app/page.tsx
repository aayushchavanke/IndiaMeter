"use client";

import { useMemo, useState } from "react";
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight, BarChart3, BookOpen,
  ChevronDown, ChevronRight, CircleHelp, Compass, Database, Download,
  ExternalLink, Eye, Filter, Globe2, HeartPulse, Leaf, MapPinned, Menu,
  Search, ShieldCheck, SlidersHorizontal, Sparkles, TrendingUp, Users, X,
} from "lucide-react";
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

type Metric = {
  id: string; label: string; value: string; change: string; direction: "up" | "down";
  unit: string; domain: string; period: string; source: string; note: string;
};

const metrics: Metric[] = [
  { id: "hdi", label: "Human development", value: "0.644", change: "+0.008", direction: "up", unit: "HDI value", domain: "Human development", period: "2022", source: "UNDP Human Development Report", note: "National benchmark. Not a district estimate." },
  { id: "mpi", label: "Multidimensional poverty", value: "11.28%", change: "−8.7 pp", direction: "up", unit: "Population share", domain: "Poverty & living", period: "2019–21", source: "NITI Aayog / UNDP National MPI", note: "Illustrative UI fixture; replace with a validated source record." },
  { id: "life", label: "Life expectancy", value: "67.7", change: "+1.2 yrs", direction: "up", unit: "Years at birth", domain: "Health & nutrition", period: "2020–22", source: "Sample Registration System", note: "Reference period and release vintage must accompany production values." },
  { id: "gni", label: "GNI per capita", value: "$6,951", change: "+4.1%", direction: "up", unit: "2021 PPP dollars", domain: "Economy & income", period: "2022", source: "UNDP / World Bank", note: "PPP benchmark; this is not household income." },
];

const trend = [
  { year: "2015", hdi: 0.624, mpi: 24.8 },
  { year: "2016", hdi: 0.628, mpi: 23.3 },
  { year: "2017", hdi: 0.632, mpi: 21.6 },
  { year: "2018", hdi: 0.636, mpi: 19.8 },
  { year: "2019", hdi: 0.639, mpi: 17.5 },
  { year: "2020", hdi: 0.637, mpi: 16.1 },
  { year: "2021", hdi: 0.641, mpi: 13.8 },
  { year: "2022", hdi: 0.644, mpi: 11.28 },
];

const domains = [
  { name: "Education", detail: "Access, learning & completion", icon: BookOpen, count: 8 },
  { name: "Health & nutrition", detail: "Health outcomes & nutrition", icon: HeartPulse, count: 12 },
  { name: "Economy & income", detail: "Jobs, income & productivity", icon: TrendingUp, count: 9 },
  { name: "Poverty & living", detail: "Deprivation & living standards", icon: Users, count: 10 },
  { name: "Environment", detail: "Air, water & ecological health", icon: Leaf, count: 11 },
  { name: "Governance & freedom", detail: "Institutions, rights & media", icon: ShieldCheck, count: 8 },
];

const districts = [
  { name: "Pune", state: "Maharashtra", status: "Coverage available", coverage: 78, tag: "Urban & industrial" },
  { name: "Thane", state: "Maharashtra", status: "Coverage available", coverage: 71, tag: "Urban & peri-urban" },
  { name: "Gadchiroli", state: "Maharashtra", status: "Partial coverage", coverage: 42, tag: "Tribal & forest" },
  { name: "Ernakulam", state: "Kerala", status: "Coverage available", coverage: 82, tag: "Coastal & urban" },
];

function SectionLabel({ children }: { children: React.ReactNode }) {
  return <div className="text-[11px] font-bold uppercase tracking-[.16em] text-forest">{children}</div>;
}

function DemoPill() {
  return <span className="inline-flex items-center gap-1 rounded-full border border-amber-200 bg-amber-50 px-2.5 py-1 text-[10px] font-bold uppercase tracking-wide text-amber-800"><span className="h-1.5 w-1.5 rounded-full bg-amber-500" /> Demo data</span>;
}

function IndiaIllustration() {
  const states = [
    [142, 28, 38, 44], [182, 42, 36, 40], [220, 58, 30, 35], [124, 76, 36, 40],
    [165, 91, 40, 42], [205, 101, 38, 44], [114, 124, 40, 43], [157, 139, 39, 40],
    [197, 151, 34, 43], [235, 135, 26, 36], [139, 185, 38, 43], [179, 195, 34, 43],
    [213, 202, 28, 42], [161, 244, 30, 45], [188, 282, 23, 42], [146, 305, 19, 36],
  ];
  return (
    <svg viewBox="0 0 330 380" className="h-full w-full" role="img" aria-label="Stylised map illustration of India; not an administrative boundary map">
      <defs><clipPath id="indiaClip"><path d="M108 18 L151 12 180 32 217 45 241 78 228 107 252 128 242 164 218 183 226 218 206 245 199 282 177 322 161 365 140 343 132 304 111 277 119 244 99 220 88 184 65 162 77 129 91 98 79 69 96 46 Z" /></clipPath></defs>
      <path d="M108 18 L151 12 180 32 217 45 241 78 228 107 252 128 242 164 218 183 226 218 206 245 199 282 177 322 161 365 140 343 132 304 111 277 119 244 99 220 88 184 65 162 77 129 91 98 79 69 96 46 Z" fill="#E5F1EC" stroke="#79A99C" strokeWidth="2.2" />
      <g clipPath="url(#indiaClip)">
        {states.map(([x,y,w,h],i) => <rect key={i} x={x} y={y} width={w} height={h} rx="5" fill={["#B8DCD0","#8DC7B6","#D2E8DF","#6FAF9F"][i%4]} stroke="#F6F8F7" strokeWidth="2" />)}
        <path d="M50 112 L280 120 M70 175 L240 180 M105 230 L218 233 M120 70 L210 290 M170 20 L155 360" stroke="#F6F8F7" strokeWidth="2" opacity=".8" />
      </g>
      <circle cx="167" cy="165" r="8" fill="#147D78" stroke="white" strokeWidth="4" />
      <circle cx="167" cy="165" r="16" fill="none" stroke="#147D78" strokeOpacity=".3" strokeWidth="2" />
      <text x="180" y="159" fontSize="9" fill="#145D56" fontWeight="700">Central India</text>
      <text x="23" y="365" fontSize="8" fill="#718096">Conceptual illustration • not for geographic measurement</text>
    </svg>
  );
}

export default function Home() {
  const [activeDomain, setActiveDomain] = useState("All domains");
  const [query, setQuery] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);
  const [selectedMetric, setSelectedMetric] = useState("hdi");
  const visibleMetrics = useMemo(() => metrics.filter(m => activeDomain === "All domains" || m.domain === activeDomain), [activeDomain]);
  const filteredDistricts = districts.filter(d => d.name.toLowerCase().includes(query.toLowerCase()) || d.state.toLowerCase().includes(query.toLowerCase()));
  const selected = metrics.find(m => m.id === selectedMetric) ?? metrics[0];

  return (
    <main className="min-h-screen">
      <header className="sticky top-0 z-30 border-b border-line bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-[1440px] items-center justify-between px-5 py-3 lg:px-10">
          <a href="#" className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-forest text-white"><Globe2 size={21} /></div>
            <div><div className="text-lg font-black tracking-tight">India<span className="text-forest">Meter</span></div><div className="text-[9px] font-semibold uppercase tracking-[.18em] text-muted">The India Development Observatory</div></div>
          </a>
          <nav className="hidden items-center gap-5 text-sm font-semibold text-slate-600 lg:flex">
            <a className="text-forest" href="#overview">Overview</a><a className="hover:text-forest" href="#domains">Domains</a><a className="hover:text-forest" href="/explore">Explore</a><a className="hover:text-forest" href="/map">Map</a><a className="hover:text-forest" href="/methodology">Research</a><a className="hover:text-forest" href="/ask">Ask</a>
          </nav>
          <div className="hidden items-center gap-2 lg:flex"><button className="rounded-lg px-3 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-50">API <ExternalLink size={13} className="ml-1 inline" /></button><button className="rounded-lg bg-ink px-4 py-2.5 text-sm font-semibold text-white hover:bg-forest">Explore data <ArrowRight size={15} className="ml-1 inline" /></button></div>
          <button aria-label="Toggle menu" className="rounded-lg p-2 hover:bg-slate-100 lg:hidden" onClick={() => setMenuOpen(!menuOpen)}>{menuOpen ? <X /> : <Menu />}</button>
        </div>
        {menuOpen && <div className="border-t border-line bg-white px-5 py-4 lg:hidden"><div className="flex flex-col gap-3 text-sm font-semibold"><a href="#overview" onClick={() => setMenuOpen(false)}>Overview</a><a href="#domains" onClick={() => setMenuOpen(false)}>Domains</a><a href="#explore" onClick={() => setMenuOpen(false)}>Explore India</a><a href="#evidence" onClick={() => setMenuOpen(false)}>Sources & methods</a></div></div>}
      </header>

      <section id="overview" className="mx-auto max-w-[1440px] px-5 pb-10 pt-10 lg:px-10 lg:pt-14">
        <div className="grid gap-8 lg:grid-cols-[1.15fr_.85fr] lg:items-center">
          <div>
            <div className="mb-5 flex flex-wrap items-center gap-2"><SectionLabel>India, in evidence</SectionLabel><span className="h-px w-8 bg-forest/30" /><DemoPill /></div>
            <h1 className="max-w-3xl text-4xl font-black leading-[1.08] tracking-[-.045em] text-ink sm:text-5xl lg:text-[62px]">A clearer picture of <span className="text-forest">how India lives.</span></h1>
            <p className="mt-5 max-w-2xl text-base leading-7 text-slate-600">Explore development, opportunity and quality of life across India. Follow the evidence from national indicators to the places and people behind the numbers.</p>
            <div className="mt-7 flex max-w-xl flex-col gap-2 rounded-2xl border border-line bg-white p-2 shadow-soft sm:flex-row">
              <div className="flex flex-1 items-center gap-3 px-3"><Search size={19} className="text-muted" /><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search a state, district or indicator..." className="w-full bg-transparent py-2 text-sm outline-none placeholder:text-slate-400" /></div>
              <a href="#explore" className="rounded-xl bg-forest px-5 py-3 text-center text-sm font-bold text-white hover:bg-[#145D56]">Explore India <ArrowRight size={15} className="ml-2 inline" /></a>
            </div>
            <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-xs text-muted"><span className="inline-flex items-center gap-1.5"><ShieldCheck size={14} className="text-forest" /> Source-aware by design</span><span className="inline-flex items-center gap-1.5"><Database size={14} className="text-forest" /> Versioned indicators</span><span className="inline-flex items-center gap-1.5"><Eye size={14} className="text-forest" /> Limitations made visible</span></div>
          </div>
          <div className="relative rounded-[28px] border border-[#D9E8E2] bg-[#ECF5F0] p-5 sm:p-7">
            <div className="absolute right-5 top-5 rounded-full bg-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-forest">Geography first</div>
            <div className="grid grid-cols-[1fr_120px] items-center gap-1 sm:grid-cols-[1fr_150px]">
              <div><div className="text-xs font-bold uppercase tracking-[.14em] text-forest">Explore the republic</div><div className="mt-2 text-2xl font-black tracking-tight text-ink">36 States & UTs</div><p className="mt-1 text-xs leading-5 text-slate-600">One connected view of India&apos;s development landscape.</p><div className="mt-5 flex gap-2"><div className="rounded-lg bg-white px-3 py-2"><div className="text-lg font-black">700+</div><div className="text-[9px] uppercase tracking-wide text-muted">Districts*</div></div><div className="rounded-lg bg-white px-3 py-2"><div className="text-lg font-black">12</div><div className="text-[9px] uppercase tracking-wide text-muted">Domains</div></div></div></div>
              <div className="h-60"><IndiaIllustration /></div>
            </div>
            <div className="mt-2 border-t border-[#D5E6DE] pt-3 text-[10px] text-slate-500">*District count depends on geography vintage and source. Map is a conceptual illustration, not an authoritative boundary layer.</div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-[1440px] px-5 pb-8 lg:px-10">
        <div className="flex flex-wrap items-end justify-between gap-3"><div><SectionLabel>National snapshot</SectionLabel><h2 className="mt-2 text-2xl font-black tracking-tight">The big picture</h2><p className="mt-1 text-sm text-muted">A selection of development benchmarks. Values below are illustrative interface fixtures.</p></div><button className="rounded-lg border border-line bg-white px-3 py-2 text-xs font-bold text-slate-600"><Filter size={14} className="mr-1.5 inline" /> Reference period: mixed</button></div>
        <div className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {visibleMetrics.map(m => <button key={m.id} onClick={() => setSelectedMetric(m.id)} className={`rounded-2xl border bg-white p-5 text-left shadow-soft transition hover:-translate-y-0.5 ${selectedMetric===m.id ? "border-forest ring-2 ring-forest/10" : "border-line"}`}>
            <div className="flex items-center justify-between gap-2"><span className="text-xs font-semibold text-slate-500">{m.label}</span><span className="rounded-lg bg-mint p-2 text-forest"><BarChart3 size={16}/></span></div>
            <div className="mt-4 flex items-end justify-between"><span className="text-3xl font-black tracking-tight">{m.value}</span><span className="mb-1 rounded-full bg-emerald-50 px-2 py-1 text-[10px] font-bold text-emerald-700">{m.change}</span></div>
            <div className="mt-2 flex items-center justify-between text-[10px] text-muted"><span>{m.unit}</span><span>{m.period}</span></div>
            <div className="mt-4 border-t border-line pt-3 text-[10px] text-slate-500">{m.source}</div>
          </button>)}
        </div>
        <div className="mt-3 flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-900"><CircleHelp size={15} className="mt-0.5 shrink-0" /><span><b>Prototype notice:</b> these cards contain illustrative values for layout development. They are not a verified current national dataset and must not be cited or used for decisions.</span></div>
      </section>

      <section id="domains" className="mx-auto max-w-[1440px] px-5 py-9 lg:px-10">
        <div className="flex flex-wrap items-end justify-between gap-4"><div><SectionLabel>Explore by dimension</SectionLabel><h2 className="mt-2 text-2xl font-black tracking-tight">Development has many dimensions.</h2><p className="mt-1 text-sm text-muted">Twelve connected domains. No single number tells the whole story.</p></div><a href="#domains" className="text-xs font-bold text-forest">View indicator catalogue <ArrowRight size={14} className="ml-1 inline"/></a></div>
        <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {domains.map((d,i) => <button key={d.name} onClick={() => setActiveDomain(d.name)} className="group rounded-2xl border border-line bg-white p-5 text-left transition hover:border-forest/50 hover:shadow-soft">
            <div className="flex items-center justify-between"><div className="grid h-10 w-10 place-items-center rounded-xl bg-mint text-forest"><d.icon size={19}/></div><ArrowUpRight size={17} className="text-slate-300 transition group-hover:text-forest"/></div>
            <h3 className="mt-4 font-bold">{d.name}</h3><p className="mt-1 text-xs text-muted">{d.detail}</p><div className="mt-4 text-[10px] font-semibold text-slate-500">{d.count} candidate indicators <span className="ml-1 text-amber-700">· not all ingested</span></div>
          </button>)}
        </div>
      </section>

      <section id="explore" className="bg-[#EDF3F0] py-10">
        <div className="mx-auto grid max-w-[1440px] gap-8 px-5 lg:grid-cols-[.9fr_1.1fr] lg:px-10">
          <div>
            <SectionLabel>Explore India</SectionLabel><h2 className="mt-2 text-2xl font-black tracking-tight">Go beyond the national average.</h2><p className="mt-2 max-w-lg text-sm leading-6 text-slate-600">A national statistic can hide enormous variation. IndiaMeter is designed to take you from broad patterns to local evidence, while showing where reliable data is and is not available.</p>
            <div className="mt-5 rounded-2xl border border-[#D8E4DE] bg-white p-4">
              <div className="flex items-center justify-between"><span className="text-xs font-bold">Geographic coverage</span><span className="text-[10px] text-muted">Illustrative layout</span></div>
              <div className="mt-4 space-y-3">{[{l:"National",w:100},{l:"State / UT",w:88},{l:"District",w:69},{l:"City / ward",w:28}].map(x=><div key={x.l}><div className="mb-1 flex justify-between text-[11px]"><span>{x.l}</span><span className="text-muted">{x.w}%</span></div><div className="h-2 overflow-hidden rounded-full bg-slate-100"><div className="h-full rounded-full bg-forest" style={{width:x.w+"%"}} /></div></div>)}</div>
              <p className="mt-3 text-[10px] leading-4 text-muted">Illustrative coverage bars. Actual coverage will be computed separately for each indicator, geography and period.</p>
            </div>
            <div className="mt-4 flex items-center gap-2 text-xs text-slate-600"><MapPinned size={16} className="text-forest"/> India → State → District → City → Ward, where supported</div>
          </div>
          <div className="rounded-2xl border border-line bg-white p-5 shadow-soft">
            <div className="flex flex-wrap items-center justify-between gap-3"><div><h3 className="font-bold">Find a district</h3><p className="mt-1 text-xs text-muted">Explore example profile entry points</p></div><span className="rounded-full bg-mint px-2.5 py-1 text-[10px] font-bold text-forest">Geography explorer</span></div>
            <div className="mt-4 flex items-center gap-2 rounded-xl border border-line px-3"><Search size={16} className="text-muted"/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Try Pune, Thane or Kerala" className="w-full py-3 text-sm outline-none"/></div>
            <div className="mt-3 divide-y divide-line">{filteredDistricts.map(d=><div key={d.name} className="flex items-center justify-between gap-3 py-3"><div><div className="text-sm font-bold">{d.name} <span className="font-normal text-muted">· {d.state}</span></div><div className="mt-1 text-[10px] text-muted">{d.tag} · {d.status}</div></div><div className="text-right"><div className="text-sm font-black">{d.coverage}%</div><div className="text-[9px] text-muted">demo coverage</div></div></div>)}
              {filteredDistricts.length===0 && <p className="py-6 text-center text-xs text-muted">No matching demo geography. Production search will use the canonical geography registry.</p>}
            </div>
            <div className="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-[10px] text-amber-900">District list and coverage figures are fictional interface fixtures. No district rankings are being asserted.</div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-[1440px] px-5 py-10 lg:px-10">
        <div className="grid gap-4 lg:grid-cols-[1.35fr_.65fr]">
          <div className="rounded-2xl border border-line bg-white p-5 shadow-soft">
            <div className="flex flex-wrap items-start justify-between gap-3"><div><SectionLabel>Development over time</SectionLabel><h2 className="mt-2 text-xl font-black">Progress needs a timeline.</h2><p className="mt-1 text-xs text-muted">Illustrative series for chart layout only.</p></div><button className="rounded-lg border border-line px-3 py-2 text-[10px] font-bold text-slate-600"><SlidersHorizontal size={13} className="mr-1 inline"/> Configure</button></div>
            <div className="mt-5 h-[260px]"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend} margin={{top:10,right:8,left:-18,bottom:0}}><defs><linearGradient id="hdiFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#1C746B" stopOpacity={.22}/><stop offset="100%" stopColor="#1C746B" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#E9EFEC" strokeDasharray="3 3" vertical={false}/><XAxis dataKey="year" tick={{fontSize:11,fill:"#718096"}} axisLine={false} tickLine={false}/><YAxis domain={[0.60,0.66]} tick={{fontSize:10,fill:"#718096"}} axisLine={false} tickLine={false}/><Tooltip contentStyle={{borderRadius:12,border:"1px solid #E5EBE8",fontSize:12}}/><Area type="monotone" dataKey="hdi" stroke="#1C746B" strokeWidth={2.5} fill="url(#hdiFill)" /></AreaChart></ResponsiveContainer></div>
            <div className="flex items-center justify-between border-t border-line pt-3 text-[10px] text-muted"><span>Selected series: {selected.label}</span><span>Reference periods must be validated</span></div>
          </div>
          <div className="rounded-2xl bg-ink p-5 text-white">
            <div className="flex items-center gap-2 text-emerald-300"><Sparkles size={17}/><SectionLabel>Signature capability</SectionLabel></div>
            <h3 className="mt-4 text-2xl font-black leading-tight">A district is more than a rank.</h3>
            <p className="mt-3 text-sm leading-6 text-slate-300">District DNA brings health, education, economy, living standards, environment and institutions into one evidence-backed profile.</p>
            <div className="mt-6 space-y-3">{["What is improving?","Where are the gaps?","How reliable is the evidence?"].map(t=><div key={t} className="flex items-center gap-2 border-b border-white/10 pb-3 text-xs"><span className="grid h-5 w-5 place-items-center rounded-full bg-white/10 text-emerald-300">✓</span>{t}</div>)}</div>
            <a href="#evidence" className="mt-6 inline-flex items-center text-xs font-bold text-emerald-300">See how evidence works <ArrowRight size={14} className="ml-2"/></a>
          </div>
        </div>
      </section>

      <section id="evidence" className="border-y border-line bg-white py-10">
        <div className="mx-auto max-w-[1440px] px-5 lg:px-10">
          <div className="max-w-2xl"><SectionLabel>Trust & evidence</SectionLabel><h2 className="mt-2 text-2xl font-black tracking-tight">Every number should come with a story.</h2><p className="mt-2 text-sm leading-6 text-slate-600">A statistic is only useful when its origin, definition, reference period and limitations are clear. IndiaMeter makes that context part of the interface.</p></div>
          <div className="mt-6 grid gap-3 md:grid-cols-3">
            {[{n:"01",t:"Indicator passport",d:"Definition, unit, denominator, source, publication date and reference period."},{n:"02",t:"Data lineage",d:"Trace raw source → validation → transformation → published observation."},{n:"03",t:"Coverage & confidence",d:"See missingness, geographic fit, sample limitations and comparability."}].map(x=><div key={x.n} className="rounded-2xl border border-line bg-canvas p-5"><div className="text-xs font-black text-forest">{x.n}</div><h3 className="mt-3 font-bold">{x.t}</h3><p className="mt-2 text-xs leading-5 text-muted">{x.d}</p></div>)}
          </div>
          <div className="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-line p-4"><div className="flex items-center gap-3"><div className="grid h-9 w-9 place-items-center rounded-lg bg-mint text-forest"><Database size={17}/></div><div><div className="text-sm font-bold">Source registry</div><div className="text-[10px] text-muted">Official statistics · surveys · research · civic datasets</div></div></div><a href="https://github.com/aayushchavanke/IndiaMeter" target="_blank" rel="noreferrer" className="text-xs font-bold text-forest">Repository <ExternalLink size={13} className="ml-1 inline"/></a></div>
        </div>
      </section>

      <footer className="mx-auto max-w-[1440px] px-5 py-8 lg:px-10">
        <div className="flex flex-col justify-between gap-5 border-b border-line pb-6 sm:flex-row sm:items-center"><div><div className="text-lg font-black">India<span className="text-forest">Meter</span></div><div className="mt-1 text-xs text-muted">The India Development Observatory</div></div><div className="flex flex-wrap gap-5 text-xs font-semibold text-slate-500"><a href="#domains">Domains</a><a href="#explore">Explore</a><a href="#evidence">Methodology</a><a href="https://github.com/aayushchavanke/IndiaMeter" target="_blank" rel="noreferrer">GitHub</a></div></div>
        <div className="flex flex-col justify-between gap-2 pt-4 text-[10px] text-muted sm:flex-row"><span>Independent public-interest data project. Not a government portal.</span><span>Prototype v0.1 · Demo figures are not for citation.</span></div>
      </footer>
    </main>
  );
}
