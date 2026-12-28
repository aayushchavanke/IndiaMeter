"use client";
import { useState } from "react";
import Link from "next/link";
import { ArrowLeft, Bot, Send, ShieldCheck, Database } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type EvidenceRecord = { indicator: string; geography: string; period: string; value: number | string; unit?: string; publisher?: string; source?: string; source_url?: string; caveats?: string };
type AskResponse = { answer: string; evidence: EvidenceRecord[]; warning?: string };

export default function AskPage() {
  const [question,setQuestion]=useState("");
  const [answer,setAnswer]=useState<{answer:string;evidence:EvidenceRecord[];warning?:string}|null>(null);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  async function submit(e:React.FormEvent) {
    e.preventDefault(); if(!question.trim()) return;
    setLoading(true); setError(""); setAnswer(null);
    try {
      const res=await fetch(API+"/v1/ask",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question})});
      if(!res.ok) throw new Error("IndiaMeter API is unavailable. Start the backend and try again.");
      setAnswer(await res.json());
    } catch(err) { setError(err instanceof Error?err.message:"Request failed"); }
    finally { setLoading(false); }
  }
  return <main className="min-h-screen bg-canvas px-5 py-8"><div className="mx-auto max-w-3xl">
    <Link href="/" className="inline-flex items-center gap-2 text-sm font-semibold text-forest"><ArrowLeft size={16}/> IndiaMeter</Link>
    <div className="mt-10 flex items-center gap-3"><div className="grid h-12 w-12 place-items-center rounded-2xl bg-forest text-white"><Bot/></div><div><p className="text-xs font-bold uppercase tracking-widest text-forest">Research assistant</p><h1 className="text-3xl font-black">Ask IndiaMeter</h1></div></div>
    <p className="mt-4 leading-7 text-slate-600">Ask about a published indicator, geography or reference period. Answers are retrieved from IndiaMeter&apos;s published observations and include source evidence. No matching data means no invented answer.</p>
    <form onSubmit={submit} className="mt-7 rounded-2xl border border-line bg-white p-3 shadow-soft"><textarea value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Example: What is the latest published MPI headcount for this dataset?" rows={3} className="w-full resize-y p-3 text-sm outline-none"/><div className="flex items-center justify-between border-t border-line pt-3"><span className="text-[11px] text-muted">Grounded retrieval · no fabricated estimates</span><button disabled={loading||!question.trim()} className="rounded-xl bg-forest px-4 py-2.5 text-sm font-bold text-white disabled:opacity-50">{loading?"Searching…": "Ask"} <Send size={14} className="ml-1 inline"/></button></div></form>
    {error&&<p className="mt-4 rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
    {answer&&<section className="mt-6 rounded-2xl border border-line bg-white p-5"><div className="flex items-center gap-2 text-xs font-bold text-forest"><ShieldCheck size={15}/> Evidence-backed response</div><p className="mt-3 leading-7">{answer.answer}</p>{answer.warning&&<p className="mt-3 text-xs text-amber-800">{answer.warning}</p>}<h2 className="mt-6 text-sm font-bold">Evidence records ({answer.evidence.length})</h2><div className="mt-3 space-y-3">{answer.evidence.map((x,i)=><article key={i} className="rounded-xl bg-canvas p-4"><div className="font-bold">{x.indicator}</div><div className="mt-1 text-sm">{x.geography} · {x.period}</div><div className="mt-2 text-lg font-black">{x.value} <span className="text-xs font-normal text-muted">{x.unit}</span></div><div className="mt-2 text-xs text-muted">{x.publisher} · {x.source}</div>{x.source_url&&<a href={x.source_url} target="_blank" rel="noreferrer" className="mt-2 inline-block text-xs font-bold text-forest underline">Open source</a>}{x.caveats&&<p className="mt-2 text-xs text-amber-800">{x.caveats}</p>}</article>)}</div></section>}
    <div className="mt-8 flex items-start gap-2 text-xs leading-5 text-muted"><Database size={15} className="mt-0.5 shrink-0"/> The assistant only searches published records. It does not treat absent observations as zero, infer missing district values or make causal claims.</div>
  </div></main>;
}
