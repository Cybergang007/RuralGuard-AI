/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: '#F4F5F1',
        surface: '#FFFFFF',
        recessed: '#ECEDE8',
        subtle: '#F8F9F6',
        line: {
          DEFAULT: '#DFE3DD',
          strong: '#C9CFC6',
          focus: '#9DA79F',
        },
        ink: {
          DEFAULT: '#252C28',
          secondary: '#4E5751',
          muted: '#737D76',
          faint: '#929B94',
        },
        rail: {
          DEFAULT: '#202B27',
          active: '#2A3833',
          hover: '#25322D',
          border: '#31403A',
          ink: '#E7EBE8',
          muted: '#9DABA4',
        },
        stage: '#171E1B',
        brand: {
          DEFAULT: '#315B48',
          hover: '#274A3A',
          active: '#1E3A2D',
          secondary: '#537765',
          tint: '#EBF1ED',
          border: '#C2D1C8',
        },
        warn: {
          DEFAULT: '#D69B42',
          text: '#8F6218',
          tint: '#FBF4E7',
          border: '#EBD3AA',
        },
        danger: {
          DEFAULT: '#B94C46',
          text: '#923530',
          tint: '#F9ECEB',
          border: '#E6BFBC',
        },
        safe: {
          DEFAULT: '#438267',
          text: '#2D604A',
          tint: '#ECF4F0',
          border: '#BDD7CB',
        },
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      borderRadius: {
        none: '0px',
        sm: '2px',
        DEFAULT: '3px',
        md: '4px',
        lg: '4px',
      },
      boxShadow: {
        popover: '0 10px 26px -8px rgba(32, 43, 39, 0.22), 0 1px 4px rgba(32, 43, 39, 0.08)',
      },
    },
  },
  plugins: [],
};
