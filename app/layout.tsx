import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "IndiaMeter | The India Development Observatory",
  description: "Explore India's development through transparent, source-backed data.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
