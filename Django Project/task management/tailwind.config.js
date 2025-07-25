/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",   //template at the route  level
    "./**/templates/**/*.html"  // template at app level
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}

