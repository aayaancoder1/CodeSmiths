import React from 'react';
import { ArrowRight, Database, FileText, Network, ShieldAlert } from 'lucide-react';
import { Link } from 'react-router-dom';

const stages = [
  { icon: FileText, title: 'Documents enter the system', detail: 'The backend has ingestion and indexing components. A safe, end-to-end upload flow still needs access controls and reliability work.' },
  { icon: Database, title: 'Retrieval finds context', detail: 'The Ask API can request relevant material from configured services. When those services are absent, the interface shows the failure.' },
  { icon: Network, title: 'Relationships add context', detail: 'Graph storage and traversal code exist, but the current graph endpoint is not tenant scoped. The explorer therefore uses labeled synthetic data.' },
  { icon: ShieldAlert, title: 'Evidence needs stronger provenance', detail: 'The current response can include source document identifiers. It does not provide inspectable passages or verified claim-to-source spans.' },
];

export default function HowItWorks() {
  return <section className="mx-auto max-w-4xl text-ui-text-primary">
    <p className="text-xs font-semibold uppercase tracking-widest text-ui-accent">Product architecture</p>
    <h1 className="mt-3 font-serif text-3xl tracking-tight sm:text-4xl">From question to evidence</h1>
    <p className="mt-4 max-w-2xl text-sm leading-7 text-ui-text-secondary">CodeSmiths connects document retrieval, relationship context, and generated answers. This page separates implemented components from capabilities that still require backend work.</p>
    <ol className="mt-10 border-t border-ui-border">
      {stages.map(({ icon: Icon, title, detail }, index) => <li key={title} className="grid gap-3 border-b border-ui-border py-6 sm:grid-cols-[48px_1fr] sm:gap-6">
        <div className="flex items-center gap-3 text-ui-accent"><span className="font-mono text-xs">0{index + 1}</span><Icon size={19} aria-hidden="true" /></div>
        <div><h2 className="text-base font-semibold">{title}</h2><p className="mt-2 max-w-2xl text-sm leading-6 text-ui-text-secondary">{detail}</p></div>
      </li>)}
    </ol>
    <div className="mt-8 flex flex-wrap gap-3"><Link to="/chat" className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast">Open Ask <ArrowRight size={16} /></Link><Link to="/knowledge-graph" className="inline-flex min-h-11 items-center rounded-md border border-ui-border px-4 text-sm font-semibold hover:bg-ui-surfaceHover">Explore the example graph</Link></div>
    <p className="mt-8 border-l-2 border-ui-warning-border pl-4 text-xs leading-6 text-ui-text-secondary">This local demo is not ready for real organizational data. Authentication, tenant isolation, durable ingestion, and verifiable citations remain tracked for later phases.</p>
  </section>;
}
