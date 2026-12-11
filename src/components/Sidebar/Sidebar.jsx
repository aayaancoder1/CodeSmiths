import React, { useEffect, useRef } from 'react';
import { NavLink } from 'react-router-dom';
import { BookOpen, Compass, FileSearch, Files, Network, Route, UserRound, Users, X } from 'lucide-react';
import BrandMark from '../Brand/BrandMark';
import { useSession } from '../../context/SessionContext';

const items = [
  { label: 'Overview', path: '/dashboard', icon: Compass },
  { label: 'Ask knowledge', path: '/chat', icon: FileSearch },
  { label: 'Documents', path: '/documents', icon: Files },
  { label: 'Knowledge graph', path: '/knowledge-graph', icon: Network },
  { label: 'How it works', path: '/how-it-works', icon: BookOpen },
];

export default function Sidebar({ open, onClose }) {
  const { account } = useSession();
  const ref = useRef(null);
  useEffect(() => {
    if (!open) return undefined;
    const previous = document.activeElement;
    ref.current?.querySelector('button')?.focus();
    const keydown = (event) => {
      if (event.key === 'Escape') onClose();
      if (event.key !== 'Tab') return;
      const focusables = [...ref.current.querySelectorAll('button, a')];
      const first = focusables[0], last = focusables.at(-1);
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    };
    document.addEventListener('keydown', keydown);
    return () => { document.removeEventListener('keydown', keydown); previous?.focus?.(); };
  }, [open, onClose]);

  return <>
    {open && <button className="fixed inset-0 z-30 bg-black/45 lg:hidden" aria-label="Close navigation" onClick={onClose} />}
    <aside ref={ref} aria-label="Workspace navigation" className={`fixed inset-y-0 left-0 z-40 flex w-[min(19rem,86vw)] flex-col border-r border-ui-border bg-ui-surface lg:static lg:w-60 lg:translate-x-0 lg:visible ${open ? 'translate-x-0 visible' : '-translate-x-full invisible'} transition-transform duration-200 ease-out lg:transition-none`}>
      <div className="flex h-20 items-center justify-between gap-3 border-b border-ui-border px-5">
        <NavLink to="/dashboard" onClick={onClose} className="flex items-center gap-3 text-ui-text-primary no-underline" aria-label="CodeSmiths overview"><BrandMark size={36} /><span className="font-semibold tracking-tight text-lg">CodeSmiths</span></NavLink>
        <button type="button" onClick={onClose} className="inline-flex h-11 w-11 items-center justify-center rounded-md text-ui-text-secondary hover:bg-ui-surface-raised lg:hidden" aria-label="Close navigation"><X size={19}/></button>
      </div>
      <div className="px-5 pt-6 pb-4"><div className="text-[11px] font-semibold uppercase tracking-[.1em] text-ui-text-secondary">{account ? 'Local workspace' : 'Demo workspace'}</div><div className="mt-1 break-words text-sm font-medium text-ui-text-primary">{account?.workspace_name || 'Northstar Operations'}</div><p className="mt-1 break-words text-xs leading-5 text-ui-text-secondary">{account?.email || 'Synthetic incident data · no account'}</p></div>
      <nav className="flex-1 space-y-1 px-3" aria-label="Primary">
        {items.map(({ label, path, icon: Icon }) => <NavLink key={path} to={path} onClick={onClose} className={({ isActive }) => `flex min-h-11 items-center gap-3 rounded-md px-3 text-sm font-medium no-underline transition-colors duration-100 ${isActive ? 'bg-ui-surface-raised text-ui-text-primary' : 'text-ui-text-secondary hover:bg-ui-surface-raised hover:text-ui-text-primary'}`}><Icon size={18} strokeWidth={1.8} aria-hidden="true"/><span>{label}</span></NavLink>)}
        {account && <NavLink to="/onboarding" onClick={onClose} className={({ isActive }) => `flex min-h-11 items-center gap-3 rounded-md px-3 text-sm font-medium no-underline ${isActive ? 'bg-ui-surface-raised text-ui-text-primary' : 'text-ui-text-secondary hover:bg-ui-surface-raised hover:text-ui-text-primary'}`}><Route size={18} strokeWidth={1.8} aria-hidden="true"/><span>Workspace setup</span></NavLink>}
        {account?.is_owner && <NavLink to="/members" onClick={onClose} className={({ isActive }) => `flex min-h-11 items-center gap-3 rounded-md px-3 text-sm font-medium no-underline ${isActive ? 'bg-ui-surface-raised text-ui-text-primary' : 'text-ui-text-secondary hover:bg-ui-surface-raised hover:text-ui-text-primary'}`}><Users size={18} strokeWidth={1.8} aria-hidden="true"/><span>Members</span></NavLink>}
        {account && <NavLink to="/login" onClick={onClose} className="flex min-h-11 items-center gap-3 rounded-md px-3 text-sm font-medium text-ui-text-secondary no-underline hover:bg-ui-surface-raised hover:text-ui-text-primary"><UserRound size={18} strokeWidth={1.8} aria-hidden="true"/><span>Account</span></NavLink>}
      </nav>
      <div className="border-t border-ui-border px-5 py-5 text-xs leading-5 text-ui-text-secondary">{account ? 'Private local workspace. Inspect source passages before relying on generated answers.' : 'An exploratory demo. Sign in to upload documents and ask questions.'}</div>
    </aside>
  </>;
}
