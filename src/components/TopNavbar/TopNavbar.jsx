import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, Search } from 'lucide-react';
import { useTheme } from '../../theme/ThemeProvider';
import { useSession } from '../../context/SessionContext';

const names = { '/dashboard': 'Overview', '/chat': 'Ask knowledge', '/documents': 'Documents', '/knowledge-graph': 'Knowledge graph', '/how-it-works': 'How it works', '/onboarding': 'Workspace setup', '/members': 'Members' };
export default function TopNavbar({ onOpenNavigation }) {
  const { pathname } = useLocation();
  const { preference, setPreference } = useTheme();
  const { account, signOut } = useSession();
  const [error, setError] = React.useState('');
  return <header className="flex min-h-16 items-center gap-3 border-b border-ui-border bg-ui-surface px-4 sm:px-6 lg:px-10">
    <button type="button" onClick={onOpenNavigation} className="inline-flex h-11 w-11 items-center justify-center rounded-md text-ui-text-primary hover:bg-ui-surface-raised lg:hidden" aria-label="Open navigation"><Menu size={20}/></button>
    <div className="min-w-0 flex-1 truncate text-sm text-ui-text-secondary"><Link to="/dashboard" className="hidden text-ui-text-secondary no-underline hover:text-ui-text-primary sm:inline">{account?.workspace_name || 'Northstar Operations · demo'}</Link><span className="hidden px-2 sm:inline" aria-hidden="true">/</span><span className="font-medium text-ui-text-primary">{names[pathname] || 'Workspace'}</span>{error && <span role="alert" className="block text-xs">{error}</span>}</div>
    {account ? <button type="button" onClick={async () => { try { await signOut(); setError(''); } catch (cause) { setError(cause.message); } }} className="min-h-11 text-sm text-ui-text-secondary">Sign out</button> : <Link to="/login" className="min-h-11 content-center text-sm text-ui-accent">Sign in</Link>}
    <Link to="/chat" className="inline-flex h-11 items-center gap-2 rounded-md px-3 text-sm text-ui-text-secondary no-underline hover:bg-ui-surface-raised hover:text-ui-text-primary" aria-label="Ask knowledge"><Search size={17}/><span className="hidden md:inline">Ask</span></Link>
    <label className="sr-only" htmlFor="theme-preference">Theme preference</label>
    <select id="theme-preference" value={preference} onChange={e => setPreference(e.target.value)} className="h-11 rounded-md border border-ui-border bg-ui-surface px-2 text-sm text-ui-text-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ui-accent" aria-label="Theme preference"><option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option></select>
  </header>;
}
