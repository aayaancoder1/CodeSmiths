import React from 'react';
import { Outlet } from 'react-router-dom';
import BrandMark from '../../components/Brand/BrandMark';
import { useTheme } from '../../theme/ThemeProvider';

export default function AuthLayout() {
  const { preference, setPreference } = useTheme();
  return <div className="min-h-screen bg-ui-bg text-ui-text-primary">
    <header className="mx-auto flex h-20 max-w-[1320px] items-center px-5 sm:px-10"><BrandMark size={34}/><span className="ml-3 text-lg font-semibold tracking-tight">CodeSmiths</span><label className="sr-only" htmlFor="entry-theme-preference">Theme preference</label><select id="entry-theme-preference" value={preference} onChange={event => setPreference(event.target.value)} className="ml-auto h-11 rounded-md border border-ui-border bg-ui-surface px-2 text-sm text-ui-text-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ui-accent"><option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option></select></header>
    <main id="main-content" className="mx-auto grid max-w-[1320px] gap-12 px-5 py-10 sm:px-10 lg:min-h-[calc(100vh-5rem)] lg:grid-cols-[1.15fr_.85fr] lg:items-center lg:py-16"><Outlet /></main>
  </div>;
}
