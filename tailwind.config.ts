import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}", "./components/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172B3A",
        muted: "#718096",
        canvas: "#F6F8F7",
        line: "#E5EBE8",
        forest: "#1C746B",
        mint: "#DCEFE9",
        sand: "#F4EBDD",
      },
      boxShadow: {
        soft: "0 8px 30px rgba(23, 43, 58, 0.06)",
      },
    },
  },
  plugins: [],
};
export default config;
