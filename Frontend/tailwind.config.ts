import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "var(--bg)",
        panel: "var(--panel)",
        accent: "var(--accent)",
        accentSoft: "var(--accentSoft)",
        text: "var(--text)",
        muted: "var(--muted)"
      },
      fontFamily: {
        sans: ["'Space Grotesk'", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      boxShadow: {
        orb: "0 0 60px rgba(87, 212, 255, 0.45)"
      }
    }
  },
  plugins: []
};

export default config;

