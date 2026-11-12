/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        github: {
          bg: "#0D1117",
          sidebar: "#010409",
          card: "#161B22",
          cardHover: "#1C2128",
          secondary: "#21262D",
          border: "#30363D",
          text: "#E6EDF3",
          secondaryText: "#8B949E",
          muted: "#6E7681",
          blue: "#4493F8",
          green: "#238636",
          greenHover: "#2EA043",
          danger: "#DA3633",
          warning: "#D29922",
          editing: "#E3A44C",
        }
      },
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', 'Helvetica', 'Arial', 'sans-serif'],
        mono: ['ui-monospace', 'SFMono-Regular', '"SF Mono"', 'Menlo', 'Consolas', '"Liberation Mono"', 'monospace'],
      }
    },
  },
  plugins: [],
}
