/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/renderer/index.html",
    "./src/renderer/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        wealth: {
          900: "#0f3d39",
          800: "#115e59",
          700: "#0d9488",
          500: "#0d9488",
          200: "#a3d9cdff",
          100: "#ccfbf1ff",
          50: "#c3faf6ff",
          20: "#a3d9cdff",
        },
        teal: {
          900: "#0f3d39",
          800: "#115e59",
          700: "#0d9488",
          600: "#0f766e",
          500: "#14b8a6",
          200: "#a3d9cd",
          100: "#ccfbf1",
          50: "#c3faf6",
        },
        gold: {
          600: "#d97706",
          500: "#f59e0b",
          400: "#fbbf24",
          300: "#f4bc5bff",
          200: "#ffd792ff",
          100: "#fef3c7",
          50: "#fff1d3ff",
        },
        gray: {
          750: "#2d3748",
          850: "#1a202c",
          950: "#0d1117",
        },
        // Backward-compatible aliases mapped to the same palette
        brand: {
          700: "#0d9488",
          800: "#115e59",
          900: "#0f3d39",
        },
        cream: {
          light: "#fff1d3ff",
          DEFAULT: "#fef3c7",
          dark: "#ffd792ff",
        },
      },
    },
  },
  plugins: [],
};
