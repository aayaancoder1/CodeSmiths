const themeColor = (name) => `rgb(var(--${name}) / <alpha-value>)`

/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: Object.fromEntries([50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950].map((shade) => [shade, themeColor(`brand-${shade}`)])),
        ui: {
          bg: themeColor('ui-bg'),
          surface: themeColor('ui-surface'),
          'surface-raised': themeColor('ui-surface-hover'),
          surfaceHover: themeColor('ui-surface-hover'),
          accent: 'var(--accent)',
          'accent-contrast': 'var(--accent-contrast)',
          focus: 'var(--focus-ring)',
          border: themeColor('ui-border'),
          borderHover: themeColor('ui-border-hover'),
          divider: themeColor('ui-divider'),
          text: {
            primary: themeColor('ui-text-primary'),
            secondary: themeColor('ui-text-secondary'),
            tertiary: themeColor('ui-text-tertiary'),
            disabled: themeColor('ui-text-disabled'),
          },
          success: {
            bg: themeColor('ui-success-bg'),
            border: themeColor('ui-success-border'),
            text: themeColor('ui-success-text'),
            solid: themeColor('ui-success-solid'),
          },
          warning: {
            bg: themeColor('ui-warning-bg'),
            border: themeColor('ui-warning-border'),
            text: themeColor('ui-warning-text'),
            solid: themeColor('ui-warning-solid'),
          },
          danger: {
            bg: themeColor('ui-danger-bg'),
            border: themeColor('ui-danger-border'),
            text: themeColor('ui-danger-text'),
            solid: themeColor('ui-danger-solid'),
          },
          info: {
            bg: themeColor('ui-info-bg'),
            border: themeColor('ui-info-border'),
            text: themeColor('ui-info-text'),
            solid: themeColor('ui-info-solid'),
          },
        },
      },
      fontFamily: { sans: ['Inter', 'Outfit', 'system-ui', 'sans-serif'] },
      spacing: {
        '4': '4px', '8': '8px', '12': '12px', '16': '16px',
        '20': '20px', '24': '24px', '32': '32px', '40': '40px', '48': '48px',
      },
    },
  },
  plugins: [],
}
