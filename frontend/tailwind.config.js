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
          bg: "rgb(var(--studio-bg) / <alpha-value>)",
          sidebar: "rgb(var(--studio-sidebar) / <alpha-value>)",
          card: "rgb(var(--studio-card) / <alpha-value>)",
          cardHover: "rgb(var(--studio-cardHover) / <alpha-value>)",
          secondary: "rgb(var(--studio-secondary) / <alpha-value>)",
          border: "rgb(var(--studio-border) / <alpha-value>)",
          text: "rgb(var(--studio-text) / <alpha-value>)",
          secondaryText: "rgb(var(--studio-secondaryText) / <alpha-value>)",
          muted: "rgb(var(--studio-muted) / <alpha-value>)",
          blue: "rgb(var(--studio-blue) / <alpha-value>)",
          primaryButton: "#f5f5f5",
          primaryButtonHover: "#d4d4d4",
          primaryButtonText: "#080808",
          green: "#555555",
          greenHover: "#626262",
          danger: "#555555",
          warning: "#c9c9c9",
          editing: "#d4d4d4",
          hover: "rgb(var(--studio-hover) / <alpha-value>)",
          selected: "rgb(var(--studio-selected) / <alpha-value>)",
          successText: "#d4d4d4",
          dangerText: "#f5f5f5",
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
