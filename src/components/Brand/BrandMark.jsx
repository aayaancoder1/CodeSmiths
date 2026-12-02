import React from 'react';
export default function BrandMark({ size = 34, className = '' }) {
  return <svg className={className} width={size} height={size} viewBox="0 0 40 40" fill="none" role="img" aria-label="CodeSmiths">
    <rect x="1" y="1" width="38" height="38" rx="9" fill="var(--accent)" />
    <path d="M29 11.5H19.5C13.7 11.5 10 15.1 10 20s3.7 8.5 9.5 8.5H29" stroke="var(--accent-contrast)" strokeWidth="3" strokeLinecap="round" />
    <path d="M17 16h12M17 24h12" stroke="var(--accent-contrast)" strokeWidth="2" strokeLinecap="round" opacity=".76" />
    <circle cx="28.5" cy="20" r="2.5" fill="var(--accent-contrast)" />
  </svg>;
}
