/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Shifting from basic blue to "Deep Space" & "Electric" tones
        dark: {
          950: '#030507', // Richer than slate-950
          900: '#070a13',
          800: '#111622',
        },
        accent: {
          glow: '#6366f1', // Electric Indigo
          cyan: '#22d3ee',
          fuchsia: '#d946ef',
        },
        primary: {
          50: '#f5f7ff',
          100: '#ebf0fe',
          200: '#ced9fd',
          300: '#a1b6fb',
          400: '#6d8bf7',
          500: '#4361ee', // A more "intelligent" vibrant blue
          600: '#3042e3',
          700: '#2633c5',
          800: '#242da0',
          900: '#232a7f',
        },
      },
      animation: {
        'slide-in': 'slideIn 0.4s cubic-bezier(0.16, 1, 0.3, 1)',
        'fade-in': 'fadeIn 0.3s ease-in-out',
        'pulse-glow': 'pulseGlow 3s ease-in-out infinite',
        'float': 'float 6s ease-in-out infinite',
        'shimmer': 'shimmer 2s linear infinite',
        'spin-slow': 'spin 12s linear infinite',
      },
      keyframes: {
        shimmer: {
          '0%': { backgroundPosition: '-1000px 0' },
          '100%': { backgroundPosition: '1000px 0' },
        },
        slideIn: {
          '0%': { transform: 'translateX(20px)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        fadeIn: {
          '0%': { opacity: '0', filter: 'blur(4px)' },
          '100%': { opacity: '1', filter: 'blur(0)' },
        },
        pulseGlow: {
          '0%, 100%': { opacity: '0.4', transform: 'scale(1)' },
          '50%': { opacity: '0.8', transform: 'scale(1.05)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-10px)' },
        }
      },
      backgroundImage: {
        'glass-gradient': 'linear-gradient(110deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0) 100%)',
        'mesh-pattern': "url('https://grainy-gradients.vercel.app/noise.svg')",
      },
      boxShadow: {
        'glow-primary': '0 0 20px -5px rgba(67, 97, 238, 0.3)',
        'glow-accent': '0 0 25px -5px rgba(168, 85, 247, 0.4)',
      }
    },
  },
  plugins: [],
}