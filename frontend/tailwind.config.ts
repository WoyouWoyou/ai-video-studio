import type {Config} from 'tailwindcss';

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Fraunces"', 'Georgia', 'serif'],
        body: ['"Noto Sans SC"', 'ui-sans-serif', 'system-ui']
      }
    }
  },
  plugins: []
} satisfies Config;

