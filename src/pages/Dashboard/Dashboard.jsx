import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, FileSearch, Files, Network, RefreshCw } from 'lucide-react';
import { dashboardService } from '../../services/dashboardService';
import { useSession } from '../../context/SessionContext';
import { workspaceApi, workspaceRequest } from '../../services/workspaceApi';

const paths = [
  { to: '/chat', icon: FileSearch, title: 'Ask a question', description: 'Explore an incident and inspect the evidence returned with an answer.' },
  { to: '/documents', icon: Files, title: 'Review documents', description: 'Browse the clearly labeled sample material and its processing state.' },
  { to: '/knowledge-graph', icon: Network, title: 'Explore relationships', description: 'Inspect the graph view and see when live relationship data is unavailable.' },
];

export default function Dashboard() {
  const { account } = useSession();
  if (account) return <WorkspaceDashboard account={account} />;
  return <DemoDashboard />;
}

function WorkspaceDashboard({ account }) {
  const [state, setState] = useState({ loading: true, error: '', documents: [], jobs: [], inquiries: [], activity: [] });
  const load = useCallback(() => {
    const controller = new AbortController();
    setState(value => ({ ...value, loading: true, error: '' }));
    Promise.all([workspaceApi.documents(controller.signal), workspaceApi.jobs(controller.signal), workspaceRequest('/api/conversations', { signal: controller.signal })])
      .then(async ([documents, jobs, inquiries]) => {
        const activity = await workspaceRequest('/audit?limit=8', { signal: controller.signal }).catch(() => []);
        if (!controller.signal.aborted) setState({ loading: false, error: '', documents, jobs, inquiries, activity });
      })
      .catch(error => { if (!controller.signal.aborted) setState(value => ({ ...value, loading: false, error: error.message })); });
    return controller;
  }, []);
  useEffect(() => { const controller = load(); return () => controller.abort(); }, [load]);
  const pending = state.jobs.filter(job => job.status === 'pending' || job.status === 'running').length;
  const failed = state.jobs.filter(job => job.status === 'failed').length;
  const next = state.documents.length === 0 ? { to: '/documents', title: 'Add your first document', body: 'Upload a source to start building a searchable knowledge library.' } : failed ? { to: '/documents', title: 'Review an indexing failure', body: 'A processing job needs attention before its source is ready.' } : pending ? { to: '/documents', title: 'Check indexing progress', body: 'Uploaded sources become searchable after processing completes.' } : { to: '/chat', title: 'Ask about your sources', body: 'Explore the indexed material and inspect the evidence behind an answer.' };
  return <section className="max-w-5xl text-ui-text-primary"><header className="border-b border-ui-border pb-7"><p className="text-xs font-semibold uppercase tracking-widest text-ui-accent">Local workspace</p><h1 className="mt-3 break-words font-serif text-4xl tracking-tight">{account.workspace_name}</h1><p className="mt-4 text-sm leading-7 text-ui-text-secondary">Follow questions back to the documents and relationships that support them.</p></header>
    {state.loading && <p role="status" className="mt-7 text-sm">Loading workspace activity…</p>}
    {state.error && <div role="alert" className="mt-7 border border-ui-border p-5"><strong>Workspace overview unavailable</strong><p className="mt-2 text-sm">{state.error}</p><button type="button" onClick={load} className="mt-3 min-h-11 text-sm text-ui-accent underline">Try again</button></div>}
    {!state.loading && !state.error && <div className="grid gap-10 pt-8 lg:grid-cols-[minmax(0,1.5fr)_minmax(260px,.85fr)]"><div><h2 className="text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Next action</h2><Link to={next.to} className="mt-4 flex min-h-28 items-center gap-4 border-y border-ui-border py-5 text-ui-text-primary"><span className="flex-1"><strong className="block text-lg">{next.title}</strong><span className="mt-2 block text-sm leading-6 text-ui-text-secondary">{next.body}</span></span><ArrowRight size={18}/></Link><h2 className="mt-10 text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Recent documents</h2>{state.documents.length ? <ul className="mt-4 divide-y divide-ui-border border-y border-ui-border">{state.documents.slice(0,5).map(doc => <li key={doc.id}><Link to="/documents" className="flex min-h-14 items-center justify-between gap-3 text-sm text-ui-text-primary"><span className="min-w-0 truncate">{doc.title}</span><span className="shrink-0 text-xs text-ui-text-secondary">Version {doc.current_version}</span></Link></li>)}</ul> : <p className="mt-4 text-sm text-ui-text-secondary">No accessible documents yet.</p>}<h2 className="mt-10 text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Recent inquiries</h2>{state.inquiries.length ? <ul className="mt-4 divide-y divide-ui-border border-y border-ui-border">{state.inquiries.slice(0,4).map(item => <li key={item.id}><Link to="/chat" className="block py-4 text-sm text-ui-text-primary">{item.title}</Link></li>)}</ul> : <p className="mt-4 text-sm text-ui-text-secondary">No saved inquiries yet.</p>}</div><aside className="border-t border-ui-border pt-6 lg:border-l lg:border-t-0 lg:pl-7 lg:pt-0"><h2 className="text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Processing</h2><p className="mt-4 text-sm leading-6">{pending ? `${pending} job${pending === 1 ? '' : 's'} pending or running.` : 'No jobs are currently pending.'}</p>{failed > 0 && <p className="mt-2 text-sm text-ui-danger">{failed} job{failed === 1 ? '' : 's'} failed. Review Documents to retry.</p>}<Link to="/documents" className="mt-3 inline-block text-sm text-ui-accent underline">View document status</Link><h2 className="mt-10 text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Recent activity</h2>{state.activity.length ? <ul className="mt-4 space-y-4">{state.activity.slice(0,5).map(item => <li key={item.id} className="border-t border-ui-border pt-3 text-sm"><span className="font-medium">{item.operation.replaceAll('.', ' ')}</span><span className="mt-1 block text-xs text-ui-text-secondary">{new Date(item.timestamp).toLocaleString()}</span></li>)}</ul> : <p className="mt-4 text-sm leading-6 text-ui-text-secondary">No owner-visible activity was returned.</p>}<p className="mt-8 text-xs leading-5 text-ui-text-secondary">Lists show the latest authorized records. Model generation requires a separately configured service; source search works independently.</p></aside></div>}
  </section>;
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
        <div className="mt-7 border-t border-ui-border pt-5"><h3 className="text-sm font-semibold text-ui-text-primary">About this demo</h3><p className="mt-2 text-sm leading-6 text-ui-text-secondary">The sample documents and organization are fictional. Create a local workspace to upload documents and inspect real source passages.</p></div>
      </section>
    </div>
  </div>;
}
