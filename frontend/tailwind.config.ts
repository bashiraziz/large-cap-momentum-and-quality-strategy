import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        canvas: "#f4f0e8",
        ink: "#172126",
        accent: "#1f6f5f",
        accentSoft: "#dfeee9",
        border: "#d6d0c4",
        panel: "#fffdf9",
        warn: "#6d3d17",
        warnSoft: "#f8ead8"
      },
      fontFamily: {
        sans: ["'IBM Plex Sans'", "system-ui", "sans-serif"],
        serif: ["'Cormorant Garamond'", "serif"]
      },
      boxShadow: {
        card: "0 18px 45px rgba(23, 33, 38, 0.08)"
      }
    }
  },
  plugins: []
};

export default config;

