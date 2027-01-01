import type { Metadata } from "next";
import "./globals.css";
import { ExperienceProvider } from "../components/ExperienceProvider";
import SiteHeader from "../components/SiteHeader";
export const metadata: Metadata = {
 title: "IndiaMeter | The India Development Observatory",
 description: "Explore India's development through transparent, source-backed data.",
};
export default function RootLayout({children}:{children:React.ReactNode}){
 return <html lang="en" suppressHydrationWarning><body><ExperienceProvider><SiteHeader/>{children}</ExperienceProvider></body></html>;
}