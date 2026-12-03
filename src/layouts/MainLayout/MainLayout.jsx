import React, { useCallback, useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from '../../components/Sidebar/Sidebar';
import TopNavbar from '../../components/TopNavbar/TopNavbar';
import { useSession } from '../../context/SessionContext';

export default function MainLayout() {
  const [open, setOpen] = useState(false);
  const { account, notice } = useSession();
  const close = useCallback(() => setOpen(false), []);
  const location = useLocation();
  React.useEffect(() => { close(); }, [location.pathname, close]);
  return <div className="flex min-h-screen bg-ui-bg text-ui-text-primary">
    <a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50 focus:rounded-md focus:bg-ui-surface focus:px-4 focus:py-2 focus:text-ui-text-primary">Skip to content</a>
    <Sidebar open={open} onClose={close} />
    <div className="flex min-w-0 flex-1 flex-col">
      <TopNavbar onOpenNavigation={() => setOpen(true)} />
      <main className="min-w-0 flex-1 px-4 py-6 sm:px-6 lg:px-10 lg:py-9" id="main-content" tabIndex={-1}><div className="mx-auto w-full max-w-[1280px]">{notice && <p role="alert" className="mb-4 rounded-md border border-ui-border bg-ui-surface p-4 text-sm">{notice}</p>}<Outlet key={account?.user_id || 'demo'} /></div></main>
    </div>
  </div>;
}
