/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        glass: 'rgba(15, 23, 42, 0.7)',
        accent: '#06b6d4',
      },
      backdropBlur: {
        xs: '2px',
      },
    },
  },
  plugins: [],
}
