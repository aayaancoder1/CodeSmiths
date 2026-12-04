import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, FileSearch, Files, Network, RefreshCw } from 'lucide-react';
import { dashboardService } from '../../services/dashboardService';
import { useSession } from '../../context/SessionContext';

const paths = [
  { to: '/chat', icon: FileSearch, title: 'Ask a question', description: 'Explore an incident and inspect the evidence returned with an answer.' },
  { to: '/documents', icon: Files, title: 'Review documents', description: 'Browse the clearly labeled sample material and its processing state.' },
  { to: '/knowledge-graph', icon: Network, title: 'Explore relationships', description: 'Inspect the graph view and see when live relationship data is unavailable.' },
];

export default function Dashboard() {
  const { account } = useSession();
  if (account) return <section className="max-w-3xl"><h1 className="font-serif text-4xl tracking-tight">{account.workspace_name}</h1><p className="mt-4 text-base leading-7 text-ui-text-secondary">Build your knowledge library, inspect source passages, and keep inquiries with their supporting evidence.</p><div className="mt-8 divide-y divide-ui-border border-y border-ui-border">{paths.map(({ to, icon: Icon, title }) => <Link key={to} to={to} className="flex min-h-20 items-center gap-4 py-5 text-ui-text-primary"><Icon size={22} className="text-ui-accent"/><span className="flex-1 font-semibold">{title}</span><ArrowRight size={18}/></Link>)}</div><p className="mt-6 text-sm leading-6 text-ui-text-secondary">Indexing status is available in Documents. Answer generation depends on the configured model service; source search works independently.</p></section>;
  return <DemoDashboard />;
}

function DemoDashboard() {
  const [snapshot, setSnapshot] = useState({ status: 'loading', data: null });
  const load = useCallback(async () => {
    setSnapshot({ status: 'loading', data: null });
    try {
      const result = await dashboardService.getOverviewMetrics();
      setSnapshot({ status: 'ready', data: result.raw });
    } catch {
      setSnapshot({ status: 'unavailable', data: null });
    }
  }, []);
  useEffect(() => { load(); }, [load]);

  return <div className="pb-10">
    <div className="border-b border-ui-border pb-8">
      <p className="text-xs font-semibold uppercase tracking-[.13em] text-ui-accent">Demo workspace · Northstar Operations</p>
      <h1 className="mt-4 font-serif text-3xl tracking-tight text-ui-text-primary sm:text-4xl">Find the thread behind an answer.</h1>
      <p className="mt-3 max-w-2xl text-sm leading-7 text-ui-text-secondary sm:text-base">Trace questions across sample documents, inspect what supports a response, and see how knowledge connects. This workspace uses synthetic examples.</p>
      <Link to="/chat" className="mt-6 inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast no-underline hover:opacity-90">Start with a question <ArrowRight size={17} aria-hidden="true" /></Link>
    </div>

    <div className="grid gap-10 pt-8 lg:grid-cols-[minmax(0,1.6fr)_minmax(260px,.8fr)]">
      <section aria-labelledby="explore-title">
        <h2 id="explore-title" className="text-xs font-semibold uppercase tracking-[.13em] text-ui-text-secondary">Explore the workspace</h2>
        <div className="mt-4 divide-y divide-ui-border border-y border-ui-border">
          {paths.map(({ to, icon: Icon, title, description }) => <Link key={to} to={to} className="group flex min-h-[100px] items-start gap-4 py-5 text-ui-text-primary no-underline hover:bg-ui-surface-raised sm:items-center sm:px-3">
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-ui-surface-raised text-ui-accent"><Icon size={20} strokeWidth={1.8} aria-hidden="true" /></span>
            <span className="min-w-0 flex-1"><span className="block font-semibold">{title}</span><span className="mt-1 block text-sm leading-6 text-ui-text-secondary">{description}</span></span>
            <ArrowRight size={17} className="mt-3 shrink-0 text-ui-text-secondary group-hover:text-ui-accent" aria-hidden="true" />
          </Link>)}
        </div>
      </section>

      <section aria-labelledby="status-title" className="self-start border-t border-ui-border pt-5 lg:border-l lg:border-t-0 lg:pl-7 lg:pt-0">
        <h2 id="status-title" className="text-xs font-semibold uppercase tracking-[.13em] text-ui-text-secondary">Backend status</h2>
        {snapshot.status === 'loading' && <p role="status" className="mt-5 text-sm text-ui-text-secondary">Checking the local service…</p>}
        {snapshot.status === 'unavailable' && <div className="mt-5"><p className="font-semibold text-ui-text-primary">Service unavailable</p><p className="mt-2 text-sm leading-6 text-ui-text-secondary">Live answers and indexing need the local backend and its dependencies. You can still inspect the sample workspace.</p><button type="button" onClick={load} className="mt-4 inline-flex min-h-11 items-center gap-2 rounded-md border border-ui-border px-3 text-sm font-medium text-ui-text-primary hover:bg-ui-surface-raised"><RefreshCw size={15} aria-hidden="true" /> Check again</button></div>}
        {snapshot.status === 'ready' && <div className="mt-5"><p className="font-semibold text-ui-text-primary">Local service responded</p><p className="mt-2 text-sm leading-6 text-ui-text-secondary">This status endpoint responds. It does not confirm that retrieval, indexing, generation, or access controls are ready.</p><dl className="mt-4 space-y-3 text-sm">{[['Graph nodes', snapshot.data?.nodes_count], ['Relationships', snapshot.data?.relationships_count]].map(([label, value]) => <div key={label} className="flex justify-between gap-3 border-t border-ui-border pt-3"><dt className="text-ui-text-secondary">{label}</dt><dd className="font-medium tabular-nums text-ui-text-primary">{typeof value === 'number' ? value.toLocaleString() : 'Unavailable'}</dd></div>)}</dl></div>}
        <div className="mt-7 border-t border-ui-border pt-5"><h3 className="text-sm font-semibold text-ui-text-primary">About this demo</h3><p className="mt-2 text-sm leading-6 text-ui-text-secondary">The sample documents and organization are fictional. Secure accounts, tenant isolation, and production ingestion require further backend work.</p></div>
      </section>
    </div>
  </div>;
}
