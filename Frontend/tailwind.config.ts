import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#08131f",
        panel: "#0f2133",
        accent: "#57d4ff",
        accentSoft: "#9be8ff",
        text: "#e8f2ff",
        muted: "#8fa8c0"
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

