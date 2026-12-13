/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#19201d",
        paper: "#f6f5f1",
        moss: "#315548",
        coral: "#e77452",
      },
      fontFamily: {
        display: ["Georgia", "serif"],
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 16px 48px rgba(25, 32, 29, 0.08)",
      },
    },
  },
  plugins: [],
};
