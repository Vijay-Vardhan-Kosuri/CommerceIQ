/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#f8f7f4",
        surface: "#ffffff",
        border: "#e5e2da",
        charcoal: "#1f2421",
        muted: "#5c645e",
        forest: {
          DEFAULT: "#2d6a4f",
          hover: "#24543e",
          soft: "#edf5f0",
        },
        amberwarm: {
          DEFAULT: "#d97706",
          soft: "#fef5e7",
        },
      },
    },
  },
  plugins: [],
};
