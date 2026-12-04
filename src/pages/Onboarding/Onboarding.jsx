import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, Check, HelpCircle, FileText, Network } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { workspaceApi, workspaceRequest } from '../../services/workspaceApi';

const KEY = 'codesmiths.demo.onboarding.step';
const steps = [
  { title: 'Welcome to CodeSmiths', eyebrow: '01 / Orientation', body: 'Trace a question through documents, sources, and relationships. This guided tour uses synthetic example material.', note: 'No account or production workspace is created.' },
  { title: 'Your demo workspace', eyebrow: '02 / Workspace', body: 'Northstar Operations is a sample workspace for exploring the interface. It contains illustrative incident names and relationships.', note: 'Workspace creation and isolation require the planned authentication and tenant work.' },
  { title: 'Organization context', eyebrow: '03 / Context', body: 'Real workspaces will need organization details to organize knowledge and apply access rules.', note: 'This tour does not collect or save organization data.' },
  { title: 'Choose your role', eyebrow: '04 / Preferences', body: 'In a connected workspace, role and preferences should shape relevant questions and permissions.', note: 'Roles are not enforced by the current backend, so this tour does not pretend to assign one.' },
  { title: 'Choose knowledge sources', eyebrow: '05 / Sources', body: 'Documents and connected systems are intended to supply the source material behind answers.', note: 'No integration is connected in this demonstration.' },
  { title: 'Inspect sample documents', eyebrow: '06 / Documents', body: 'Open the sample library to inspect illustrative document names, types, and relationships.', note: 'The library is synthetic. Live upload and catalog access remain unavailable.', href: '/documents', action: 'Open sample library', icon: FileText },
  { title: 'Understand processing', eyebrow: '07 / Indexing', body: 'A real document must be processed and indexed before it can support a question.', note: 'This tour does not simulate indexing. No document has been uploaded.', href: '/how-it-works', action: 'See the architecture' },
  { title: 'Ask your first question', eyebrow: '08 / Ask', body: 'Try a question in Ask. It calls the existing local API and gives a clear recovery state if services are unavailable.', note: 'Do not enter private organizational data until access controls are repaired.', href: '/chat', action: 'Open Ask', icon: HelpCircle },
  { title: 'Read the evidence limits', eyebrow: '09 / Evidence', body: 'An answer may include source document identifiers. Open a reference to inspect what the API returned.', note: 'Source passages and claim-level verification are not available yet. A document name alone does not verify an answer.', href: '/chat', action: 'Inspect Ask' },
  { title: 'Explore connections', eyebrow: '10 / Continue', body: 'Use the graph to inspect how the example incident, service, infrastructure, and discussion connect.', note: 'The graph is synthetic until live graph access can be safely scoped.', href: '/knowledge-graph', action: 'Open example graph', icon: Network },
];

function initialStep() {
  try { const stored = Number(localStorage.getItem(KEY)); return Number.isInteger(stored) && stored >= 0 && stored < steps.length ? stored : 0; } catch { return 0; }
}

export default function Onboarding() {
  const { account } = useSession();
  return account ? <WorkspaceOnboarding account={account} /> : <DemoOnboarding />;
}

function DemoOnboarding() {
  const [index, setIndex] = useState(initialStep);
  const step = steps[index];
  useEffect(() => { try { localStorage.setItem(KEY, String(index)); } catch { /* local-only fallback */ } }, [index]);
  return <section className="mx-auto max-w-3xl text-ui-text-primary">
    <div className="flex flex-wrap items-center justify-between gap-3"><p className="text-xs font-semibold uppercase tracking-widest text-ui-accent">Guided demo · {step.eyebrow}</p><Link className="text-sm text-ui-text-secondary underline hover:text-ui-text-primary" to="/dashboard">Skip tour</Link></div>
    <div className="mt-5 flex gap-1" role="progressbar" aria-label="Guided demo progress" aria-valuemin={1} aria-valuemax={steps.length} aria-valuenow={index + 1}>{steps.map((item, position) => <span key={item.title} className={`h-1 flex-1 rounded-full ${position <= index ? 'bg-ui-accent' : 'bg-ui-border'}`} aria-hidden="true" />)}</div>
    <div className="mt-12 rounded-xl border border-ui-border bg-ui-surface px-6 py-10 sm:px-10">
      <span className="flex h-12 w-12 items-center justify-center rounded-lg bg-ui-surfaceHover text-ui-accent">{step.icon ? <step.icon size={23} aria-hidden="true" /> : <Check size={23} aria-hidden="true" />}</span>
      <h1 className="mt-7 font-serif text-3xl tracking-tight sm:text-4xl">{step.title}</h1>
      <p className="mt-5 max-w-xl text-base leading-7 text-ui-text-secondary">{step.body}</p>
      <p className="mt-8 max-w-xl border-l-2 border-ui-warning-border pl-4 text-sm leading-6 text-ui-text-secondary">{step.note}</p>
      {step.href && <Link to={step.href} className="mt-8 inline-flex min-h-11 items-center gap-2 rounded-md border border-ui-border px-4 text-sm font-semibold hover:bg-ui-surfaceHover">{step.action}<ArrowRight size={16} /></Link>}
    </div>
    <div className="mt-6 flex items-center justify-between gap-3"><button type="button" disabled={index === 0} onClick={() => setIndex(value => value - 1)} className="inline-flex min-h-11 items-center gap-2 rounded-md px-4 text-sm font-medium disabled:opacity-40 hover:bg-ui-surfaceHover"><ArrowLeft size={16} />Back</button>{index < steps.length - 1 ? <button type="button" onClick={() => setIndex(value => value + 1)} className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast">Continue<ArrowRight size={16} /></button> : <Link to="/dashboard" className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast">Enter demo workspace<ArrowRight size={16} /></Link>}</div>
  </section>;
}

const workspaceSteps = [
  { title: 'Your workspace is ready', body: 'Your account and private local workspace are active. Start by adding a source your team can inspect.', action: 'Continue' },
  { title: 'Add your first document', body: 'Upload a TXT, Markdown, or PDF file. Upload acceptance starts a durable indexing job; it does not make the source searchable yet.', href: '/documents', action: 'Open documents' },
  { title: 'Wait for indexing', body: 'The Documents page shows genuine processing status. Once a job completes, search its source passages before asking a question.', href: '/documents', action: 'Inspect processing' },
  { title: 'Ask a first question', body: 'Ask about an indexed source. Your inquiry is saved to this account. If the model is unavailable, source search remains available.', href: '/chat', action: 'Open Ask knowledge' },
  { title: 'Inspect evidence and connections', body: 'Open a cited passage when an answer is available. The graph shows only relationships extracted from documents you can access.', href: '/knowledge-graph', action: 'Explore relationships' },
];

function WorkspaceOnboarding({ account }) {
  const key = `codesmiths.workspace.onboarding.${account.workspace_id}`;
  const [index, setIndex] = useState(() => {
    try { const value = Number(localStorage.getItem(key)); return Number.isInteger(value) && value >= 0 && value < workspaceSteps.length ? value : 0; } catch { return 0; }
  });
  const [status, setStatus] = useState({ loading: true, documents: 0, completed: 0, inquiries: 0, error: '' });
  const refresh = useCallback(() => {
    setStatus(value => ({ ...value, loading: true, error: '' }));
    Promise.all([workspaceApi.documents(), workspaceApi.jobs(), workspaceRequest('/api/conversations')])
      .then(([documents, jobs, inquiries]) => setStatus({ loading: false, documents: documents.length, completed: jobs.filter(job => job.status === 'completed' && job.job_type === 'document_index').length, inquiries: inquiries.length, error: '' }))
      .catch(error => setStatus(value => ({ ...value, loading: false, error: error.message })));
  }, []);
  useEffect(() => { refresh(); }, [refresh]);
  useEffect(() => { try { localStorage.setItem(key, String(index)); } catch { /* optional local progress */ } }, [index, key]);
  const step = workspaceSteps[index];
  const canContinue = index === 0 || index === 4 || (index === 1 && status.documents > 0) || (index === 2 && status.completed > 0) || (index === 3 && status.inquiries > 0);
  const progress = [true, status.documents > 0, status.completed > 0, status.inquiries > 0, false];
  return <section className="mx-auto max-w-3xl text-ui-text-primary">
    <div className="flex flex-wrap items-center justify-between gap-3"><p className="text-xs font-semibold uppercase tracking-widest text-ui-accent">Workspace setup · {index + 1} / {workspaceSteps.length}</p><Link to="/dashboard" className="text-sm text-ui-text-secondary underline">Skip setup</Link></div>
    <div className="mt-5 flex gap-1" role="progressbar" aria-label="Workspace setup progress" aria-valuemin={1} aria-valuemax={workspaceSteps.length} aria-valuenow={index + 1}>{workspaceSteps.map((item, position) => <span key={item.title} className={`h-1 flex-1 rounded-full ${position <= index ? 'bg-ui-accent' : 'bg-ui-border'}`} aria-hidden="true" />)}</div>
    <div className="mt-10 rounded-xl border border-ui-border bg-ui-surface px-6 py-9 sm:px-10"><div className="flex h-12 w-12 items-center justify-center rounded-lg bg-ui-surfaceHover text-ui-accent"><Check size={23}/></div><h1 className="mt-7 font-serif text-3xl tracking-tight sm:text-4xl">{step.title}</h1><p className="mt-5 max-w-xl text-base leading-7 text-ui-text-secondary">{step.body}</p><p className="mt-5 text-sm text-ui-text-secondary">{account.workspace_name} · {account.email}</p>
      <div className="mt-8 border-y border-ui-border py-4 text-sm leading-7"><p>Accessible documents in the latest 100: {status.documents}</p><p>Completed indexing jobs in the latest 100: {status.completed}</p><p>Saved inquiries in the latest 50: {status.inquiries}</p></div>
      {status.error && <p role="alert" className="mt-4 text-sm text-ui-danger">{status.error}</p>}
      <div className="mt-5 flex flex-wrap gap-3"><button type="button" onClick={refresh} disabled={status.loading} className="min-h-11 rounded-md border border-ui-border px-4 text-sm font-semibold">{status.loading ? 'Checking…' : 'Refresh progress'}</button>{step.href && <Link to={step.href} className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast">{step.action}<ArrowRight size={16}/></Link>}</div>
      {index === 4 && <p className="mt-6 border-l-2 border-ui-warning-border pl-4 text-sm leading-6 text-ui-text-secondary">The local model requires a separately configured test API key. A document relationship or citation is inspectable evidence, but does not independently prove every claim.</p>}
    </div>
    <div className="mt-6 flex items-center justify-between gap-3"><button type="button" disabled={index === 0} onClick={() => setIndex(value => value - 1)} className="inline-flex min-h-11 items-center gap-2 rounded-md px-4 text-sm font-medium disabled:opacity-40"><ArrowLeft size={16}/>Back</button>{index < workspaceSteps.length - 1 ? <button type="button" disabled={!canContinue || status.loading} onClick={() => setIndex(value => value + 1)} className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast disabled:opacity-40">Continue<ArrowRight size={16}/></button> : <Link to="/dashboard" className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast">Enter workspace<ArrowRight size={16}/></Link>}</div>
    {!canContinue && !status.loading && <p className="mt-3 text-right text-sm text-ui-text-secondary">Complete this step in the workspace, then refresh progress. You can skip setup at any time.</p>}
    <span className="sr-only">{progress.filter(Boolean).length} of {workspaceSteps.length} setup milestones observed.</span>
  </section>;
}


