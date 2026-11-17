/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          deep: '#241B63',
          DEFAULT: '#5B2BEF',
          light: '#A78BFA',
          pale: '#F0ECFF',
        },
        surface: {
          DEFAULT: '#F8F7FC',
          card: '#FFFFFF',
        },
        ink: {
          DEFAULT: '#171442',
          muted: '#77758F',
        },
        success: '#16A36A',
        warning: '#F59E0B',
        danger: '#EF4444',
        info: '#3B82F6',
      },
      fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
      borderRadius: { xl: '12px', '2xl': '16px' },
      boxShadow: {
        card: '0 1px 2px rgba(23,20,66,0.04), 0 8px 24px -12px rgba(23,20,66,0.12)',
        pop: '0 12px 40px -12px rgba(36,27,99,0.28)',
        focus: '0 0 0 4px rgba(91,43,239,0.14)',
      },
      keyframes: {
        'fade-in': { from: { opacity: 0, transform: 'translateY(6px)' }, to: { opacity: 1, transform: 'none' } },
        'scale-in': { from: { opacity: 0, transform: 'scale(.97)' }, to: { opacity: 1, transform: 'none' } },
        'slide-in': { from: { transform: 'translateX(-100%)' }, to: { transform: 'none' } },
        shimmer: { '100%': { transform: 'translateX(100%)' } },
      },
      animation: {
        'fade-in': 'fade-in .35s ease both',
        'scale-in': 'scale-in .18s ease both',
        'slide-in': 'slide-in .25s ease both',
        shimmer: 'shimmer 1.6s infinite',
      },
      transitionTimingFunction: { soft: 'cubic-bezier(.32,.72,0,1)' },
    },
  },
  plugins: [],
};
