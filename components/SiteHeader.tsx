"use client";
import Link from "next/link";
import { Globe2, Moon, Sun, Languages } from "lucide-react";
import { useExperience, type Language } from "./ExperienceProvider";
export default function SiteHeader(){
const {theme,toggleTheme,language,setLanguage,t}=useExperience();
return <header className="site-header"><div className="site-header-inner"><Link href="/" className="brand"><span className="brand-mark"><Globe2 size={22}/></span><span><b>India<span>Meter</span></b><small>{t("eyebrow")}</small></span></Link><nav className="site-nav"><Link href="/">{t("home")}</Link><Link href="/explore">{t("explore")}</Link><Link href="/map">{t("map")}</Link><Link href="/ask">{t("ask")}</Link><Link href="/methodology">{t("methodology")}</Link></nav><div className="site-tools"><label className="language-picker" aria-label={t("language")}><Languages size={15}/><select value={language} onChange={e=>setLanguage(e.target.value as Language)}><option value="en">English</option><option value="hi">हिन्दी</option><option value="mr">मराठी</option><option value="bn">বাংলা</option><option value="ta">தமிழ்</option><option value="te">తెలుగు</option></select></label><button className="theme-toggle" onClick={toggleTheme} aria-label={theme==="light"?"Switch to dark mode":"Switch to light mode"} title={theme==="light"?t("dark"):t("light")}>{theme==="light"?<Moon size={17}/>:<Sun size={17}/>}</button></div></div></header>
}
