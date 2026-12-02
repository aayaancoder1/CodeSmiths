import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, Check, HelpCircle, FileText, Network } from 'lucide-react';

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


