import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, FileText, Link2, Network } from 'lucide-react';

export default function Login() {
  return <>
    <section className="max-w-2xl">
      <p className="mb-5 text-sm font-semibold text-ui-accent">Knowledge, with its evidence attached.</p>
      <h1 className="max-w-[16ch] font-serif text-4xl leading-[1.08] tracking-[-.035em] text-ui-text-primary sm:text-5xl lg:text-6xl">Follow an answer back to what your team knows.</h1>
      <p className="mt-7 max-w-[60ch] text-base leading-7 text-ui-text-secondary">CodeSmiths brings company documents and their relationships into one place to investigate incidents, trace context, and inspect the sources behind a response.</p>
      <div className="mt-9 flex flex-wrap gap-3"><Link to="/onboarding" className="inline-flex min-h-12 items-center gap-2 rounded-md bg-ui-accent px-5 font-semibold text-ui-accent-contrast no-underline hover:opacity-90">Take the guided tour <ArrowRight size={17}/></Link><Link to="/dashboard" className="inline-flex min-h-12 items-center rounded-md border border-ui-border px-5 font-medium text-ui-text-primary no-underline hover:bg-ui-surface-raised">Explore the demo</Link></div>
      <p className="mt-4 text-sm text-ui-text-secondary">Demo content is synthetic. No account or production data is used.</p>
    </section>
    <section id="about-demo" className="border-t border-ui-border pt-8 lg:border-l lg:border-t-0 lg:pl-10 lg:pt-0" aria-labelledby="demo-heading">
      <h2 id="demo-heading" className="font-serif text-2xl tracking-tight">A question is the beginning.</h2>
      <p className="mt-3 max-w-md leading-6 text-ui-text-secondary">Explore the existing product path and see where its supporting systems still need work.</p>
      <ol className="mt-8 space-y-0">
        <li className="flex gap-4 border-t border-ui-border py-5"><FileText className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Find relevant material</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">Review the sample incident documents and their context.</p></div></li>
        <li className="flex gap-4 border-t border-ui-border py-5"><Link2 className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Ask, then inspect</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">See how an answer presents sources. Live generation needs backend services.</p></div></li>
        <li className="flex gap-4 border-y border-ui-border py-5"><Network className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Explore relationships</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">Open the graph explorer; unavailable data is labeled as unavailable.</p></div></li>
      </ol>
      <p className="mt-6 text-sm leading-6 text-ui-text-secondary">Secure sign-in and workspace access are planned backend work. This entry does not claim authentication.</p>
    </section>
  </>;
}
