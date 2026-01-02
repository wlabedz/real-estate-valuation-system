/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './index.html',
    './src/**/*.{vue,js,ts,jsx,tsx}',
    './node_modules/flowbite/**/*.js',
  ],
  theme: {
    extend: {
      fontFamily: {
      sans: ['Manrope', 'ui-sans-serif', 'system-ui'],
    },
      spacing: {
        '100': '100px',
      },
      borderRadius: {
        'top-3xl': '24px 24px 0 0',
      },
      colors: {
        'my-green': '#56B040',
        'my-gray': '#444444',
        'my-white': '#F3F3F3',
        'sand': '#f5f5f4',
        'linen': '#ece9e3',
        'nord-gray': '#d8dee9',
        'charcoal': '#2e2e2e',
        'mist': '#eaeaea',
        'ash': '#b0b0b0',
        'pearl': '#f0f0f0',
        'clay': '#e5e3dc',
        'driftwood': '#d7cdb8',
        'smoke': '#f5f5f5',
        'warm-stone': '#9e9e9e',
        'taupe': '#a4978e',
        'graphite': '#585858',
        'accent-blue': '#005F73',
        'accent-rust': '#B34D36',
        'my-green-dark': '#438832'
      },
    },
  },
  plugins: [require('flowbite/plugin')],
};
