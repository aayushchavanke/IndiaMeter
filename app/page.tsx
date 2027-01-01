"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Activity, ArrowRight, BookOpen, Database, Globe2, HeartPulse, Leaf, MapPinned, Search, ShieldCheck, TrendingUp } from "lucide-react";

type Observation = {
  indicator: { code: string; name: string; domain: string; unit: string };
  geography: { code: string; name: string; level: string };
  source: { code: string; name: string; publisher: string; url?: string };
  period: string; value: number; estimate_type: string; caveats?: string;
};
type Coverage = { published_observations: number; domains: { domain: string; observations: number }[]; note: string };

const API = (process.env.NEXT_PUBLIC_API_URL || "").replace(/\/$/, "");
const DOMAIN_CARDS = [
  { name: "Education", detail: "Learning, access and completion", icon: BookOpen },
  { name: "Health & nutrition", detail: "Health outcomes and nutrition", icon: HeartPulse },
  { name: "Economy & income", detail: "Jobs, income and productivity", icon: TrendingUp },
  { name: "Environment", detail: "Air, water and ecological health", icon: Leaf },
  { name: "Governance & freedom", detail: "Institutions, rights and media", icon: ShieldCheck },
  { name: "Population", detail: "Demographic change and distribution", icon: Activity },
];
const DISPLAY: Record<string, { label: string; format: (v:number)=>string }> = {
  LIFE_EXP: { label: "Life expectancy", format: v => v.toFixed(1) + " years" },
  GDP_PC_PPP: { label: "GDP per capita, PPP", format: v => "$" + Math.round(v).toLocaleString("en-IN") },
  GNI_PC_PPP: { label: "GNI per capita, PPP", format: v => "$" + Math.round(v).toLocaleString("en-IN") },
  POP_TOTAL: { label: "Total population", format: v => (v/1e7).toFixed(2) + " crore" },
  U5MR: { label: "Under-five mortality", format: v => v.toFixed(1) + " per 1,000" },
  FEMALE_LFPR_WDI: { label: "Female labour participation", format: v => v.toFixed(1) + "%" },
  LITERACY_WDI: { label: "Adult literacy", format: v => v.toFixed(1) + "%" },
};

export default function Home() {
  const [observations, setObservations] = useState<Observation[]>([]);
  const [coverage, setCoverage] = useState<Coverage | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([
      fetch(`${API}/v1/observations?geography_code=IND&limit=500`).then(r => { if (!r.ok) throw new Error("Observations API returned " + r.status); return r.json(); }),
      fetch(`${API}/v1/coverage`).then(r => { if (!r.ok) throw new Error("Coverage API returned " + r.status); return r.json(); }),
    ]).then(([rows, cov]) => {
      if (!active) return;
      setObservations(Array.isArray(rows) ? rows : []);
      setCoverage(cov);
      setError("");
    }).catch(e => { if (active) setError(e instanceof Error ? e.message : "Could not load live data."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const latest = useMemo(() => {
    const byCode = new Map<string, Observation>();
    for (const row of observations) {
      const current = byCode.get(row.indicator.code);
      if (!current || Number(row.period) > Number(current.period)) byCode.set(row.indicator.code, row);
    }
    return [...byCode.entries()].map(([code, row]) => ({ code, row, display: DISPLAY[code] })).filter(x => x.display);
  }, [observations]);
  const filtered = latest.filter(x => x.display!.label.toLowerCase().includes(query.toLowerCase()) || x.row.indicator.domain.toLowerCase().includes(query.toLowerCase()));

  return <main className="min-h-screen bg-[#f7faf8] text-slate-900">
    <header className="sticky top-0 z-20 border-b border-emerald-100 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
        <Link href="/" className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl bg-emerald-800 text-white"><Globe2 size={21}/></span><span><b className="block text-lg tracking-tight">India<span className="text-emerald-700">Meter</span></b><small className="text-[10px] uppercase tracking-[.18em] text-slate-500">The India Development Observatory</small></span></Link>
        <nav className="hidden gap-6 text-sm font-semibold text-slate-600 md:flex"><a href="#snapshot">National data</a><a href="#domains">Domains</a><a href="/explore">Explore</a><a href="/map">Map</a><a href="/methodology">Methodology</a><a href="/ask">Ask</a></nav>
        <a href="/explore" className="rounded-lg bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white">Explore data <ArrowRight className="ml-1 inline" size={15}/></a>
      </div>
    </header>

    <section className="mx-auto grid max-w-7xl gap-10 px-5 py-16 md:grid-cols-[1.2fr_.8fr] md:items-center">
      <div><div className="mb-5 inline-flex items-center gap-2 rounded-full bg-emerald-50 px-3 py-1.5 text-xs font-bold uppercase tracking-wider text-emerald-800"><Database size={14}/> Evidence, not estimates</div>
        <h1 className="max-w-3xl text-5xl font-black leading-[1.05] tracking-tight md:text-6xl">A clearer picture of <span className="text-emerald-800">how India lives.</span></h1>
        <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600">Explore development, opportunity and quality of life through source-backed indicators. Follow the evidence, inspect its origins and see where reliable data is still missing.</p>
        <div className="mt-8 flex flex-wrap gap-3"><a href="#snapshot" className="rounded-xl bg-emerald-800 px-5 py-3 font-bold text-white">View live indicators <ArrowRight className="ml-2 inline" size={16}/></a><a href="/methodology" className="rounded-xl border border-slate-300 bg-white px-5 py-3 font-bold">How we measure</a></div>
        <div className="mt-7 flex flex-wrap gap-5 text-xs text-slate-500"><span><ShieldCheck className="mr-1 inline text-emerald-700" size={14}/> Source-aware</span><span><Database className="mr-1 inline text-emerald-700" size={14}/> Versioned observations</span><span><MapPinned className="mr-1 inline text-emerald-700" size={14}/> Geography-aware</span></div>
      </div>
      <div className="rounded-3xl border border-emerald-100 bg-emerald-50 p-7"><div className="text-xs font-bold uppercase tracking-widest text-emerald-800">India, in evidence</div><div className="mt-3 text-3xl font-black">One country. Many realities.</div><p className="mt-3 text-sm leading-6 text-slate-600">National indicators are useful starting points, not substitutes for state or district evidence. IndiaMeter keeps geographic levels distinct.</p><div className="mt-7 grid grid-cols-2 gap-3"><div className="rounded-xl bg-white p-4"><div className="text-2xl font-black">{coverage?.published_observations ?? "…"}</div><div className="mt-1 text-xs text-slate-500">Published observations</div></div><div className="rounded-xl bg-white p-4"><div className="text-2xl font-black">{coverage?.domains?.length ?? "…"}</div><div className="mt-1 text-xs text-slate-500">Domains with data</div></div></div><p className="mt-4 text-[11px] text-slate-500">Counts update from the live IndiaMeter API.</p></div>
    </section>

    <section id="snapshot" className="mx-auto max-w-7xl px-5 py-12">
      <div className="flex flex-wrap items-end justify-between gap-4"><div><div className="text-xs font-bold uppercase tracking-[.18em] text-emerald-800">National snapshot</div><h2 className="mt-2 text-3xl font-black">What the data currently says</h2><p className="mt-2 text-sm text-slate-600">Latest published World Bank national observations available in the database.</p></div><label className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3"><Search size={16} className="text-slate-400"/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Filter indicators" className="w-44 py-2.5 text-sm outline-none"/></label></div>
      {loading && <div className="mt-7 rounded-2xl border border-slate-200 bg-white p-8 text-sm text-slate-500">Connecting to the live IndiaMeter database…</div>}
      {!loading && error && <div className="mt-7 rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800"><b>Live data could not be loaded.</b><p className="mt-1">{error}. Please check the API service and its CORS configuration.</p></div>}
      {!loading && !error && filtered.length===0 && <div className="mt-7 rounded-2xl border border-amber-200 bg-amber-50 p-7"><b className="text-amber-950">No published national observations are available yet.</b><p className="mt-2 text-sm leading-6 text-amber-900">The API is connected, but the database has not returned published records. We will not fill this space with invented numbers.</p></div>}
      <div className="mt-7 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map(({code,row,display})=><article key={code} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="text-sm font-semibold text-slate-500">{display!.label}</div><div className="mt-3 text-3xl font-black tracking-tight">{display!.format(row.value)}</div><div className="mt-2 text-xs text-slate-500">India · {row.period}</div><div className="mt-4 border-t border-slate-100 pt-3 text-xs text-slate-600">{row.source.publisher}: {row.source.name}</div><p className="mt-2 text-[11px] leading-5 text-slate-500">{row.caveats || "Source estimate. Review methodology and series metadata before interpretation."}</p></article>)}
      </div>
      {!loading && !error && latest.length>0 && <p className="mt-5 text-xs text-slate-500">Values are national-level source estimates. They are not state or district estimates. Periods may differ by indicator.</p>}
    </section>

    <section id="domains" className="border-y border-slate-200 bg-white py-14"><div className="mx-auto max-w-7xl px-5"><div className="text-xs font-bold uppercase tracking-[.18em] text-emerald-800">Explore by dimension</div><h2 className="mt-2 text-3xl font-black">Development has many dimensions.</h2><p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">A single number cannot describe a country. Explore the themes and inspect the availability of evidence.</p><div className="mt-7 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{DOMAIN_CARDS.map(d=><a key={d.name} href="/explore" className="rounded-2xl border border-slate-200 p-5 transition hover:border-emerald-700 hover:shadow-sm"><d.icon size={22} className="text-emerald-800"/><h3 className="mt-4 font-bold">{d.name}</h3><p className="mt-1 text-sm text-slate-500">{d.detail}</p></a>)}</div></div></section>

    <footer className="mx-auto flex max-w-7xl flex-col gap-3 px-5 py-8 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between"><span>© IndiaMeter · An open public-interest data project</span><span>Source-backed where available. Transparent where data is missing.</span></footer>
  </main>;
}
