/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef6ff",
          100: "#d9eaff",
          500: "#1f7ae0",
          600: "#1565c0",
          700: "#0f4f96",
        },
      },
    },
  },
  plugins: [],
};
