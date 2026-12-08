import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, FileText, Link2, Network } from 'lucide-react';
import { useSession } from '../../context/SessionContext';

export default function Login() {
  const { account, notice, signIn, acceptInvitation } = useSession();
  const navigate = useNavigate();
  const [register, setRegister] = useState(false);
  const [invited, setInvited] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const submit = async (event) => {
    event.preventDefault();
    if (pending) return;
    const data = new FormData(event.currentTarget);
    setPending(true); setError('');
    try {
      const values = { email: data.get('email'), password: data.get('password') };
      if (invited) await acceptInvitation({ ...values, invitation_code: data.get('invitation_code') });
      else await signIn({ ...values, ...(register ? { workspace_name: data.get('workspace_name') } : {}) }, register);
      navigate(register || invited ? '/onboarding' : '/documents');
    } catch (cause) { setError(cause.message); }
    finally { setPending(false); }
  };
  return <>
    <section className="max-w-2xl">
      <p className="mb-5 text-sm font-semibold text-ui-accent">Knowledge, with its evidence attached.</p>
      <h1 className="max-w-[16ch] font-serif text-4xl leading-[1.08] tracking-[-.035em] text-ui-text-primary sm:text-5xl lg:text-6xl">Follow an answer back to what your team knows.</h1>
      <p className="mt-7 max-w-[60ch] text-base leading-7 text-ui-text-secondary">CodeSmiths brings company documents and their relationships into one place to investigate incidents, trace context, and inspect the sources behind a response.</p>
      <div className="mt-9 flex flex-wrap gap-3"><Link to="/onboarding" className="inline-flex min-h-12 items-center gap-2 rounded-md bg-ui-accent px-5 font-semibold text-ui-accent-contrast no-underline hover:opacity-90">Take the guided tour <ArrowRight size={17}/></Link><Link to="/dashboard" className="inline-flex min-h-12 items-center rounded-md border border-ui-border px-5 font-medium text-ui-text-primary no-underline hover:bg-ui-surface-raised">Explore the demo</Link></div>
      <p className="mt-4 text-sm text-ui-text-secondary">Demo content is synthetic. No account or production data is used.</p>
    </section>
    <section id="about-demo" className="border-t border-ui-border pt-8 lg:border-l lg:border-t-0 lg:pl-10 lg:pt-0" aria-labelledby="demo-heading">
      <div className="mb-10 border-b border-ui-border pb-8">
        <h2 className="font-serif text-2xl tracking-tight">{account ? 'Your workspace is open' : invited ? 'Join a workspace' : register ? 'Create a local workspace' : 'Sign in to your workspace'}</h2>
        {account ? <Link to="/documents" className="mt-4 inline-flex min-h-11 items-center text-ui-accent">Continue to {account.workspace_name}<ArrowRight size={17}/></Link> : <form onSubmit={submit} className="mt-5 space-y-4">
          {register && <label className="block text-sm font-medium">Workspace name<input name="workspace_name" required minLength={2} maxLength={255} autoComplete="organization" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>}
          <label className="block text-sm font-medium">Email<input name="email" type="email" required autoComplete="username" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>
          <label className="block text-sm font-medium">Password<input name="password" type="password" required minLength={register || invited ? 12 : 1} maxLength={128} autoComplete={register || invited ? 'new-password' : 'current-password'} aria-describedby="password-hint" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>
          {invited && <label className="block text-sm font-medium">Invitation code<input name="invitation_code" required minLength={20} autoComplete="off" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>}
          <p id="password-hint" className="text-sm leading-6 text-ui-text-secondary">{register || invited ? 'Use at least 12 characters. ' : ''}Your session stays active across refreshes until it expires or you sign out.</p>
          {(error || notice) && <p role="alert" className="text-sm text-ui-danger">{error || notice}</p>}
          <button disabled={pending} className="min-h-11 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50">{pending ? 'Connecting…' : invited ? 'Join workspace' : register ? 'Create workspace' : 'Sign in'}</button>
          <button type="button" disabled={pending} onClick={() => { setRegister(value => invited ? false : !value); setInvited(false); setError(''); }} className="ml-3 min-h-11 text-sm text-ui-accent underline">{register || invited ? 'Already have an account?' : 'Create an account'}</button>
          {!register && <button type="button" disabled={pending} onClick={() => { setInvited(value => !value); setError(''); }} className="block min-h-11 text-sm text-ui-accent underline">{invited ? 'Back to sign in' : 'Have an invitation code?'}</button>}
        </form>}
      </div>
      <h2 id="demo-heading" className="font-serif text-2xl tracking-tight">A question is the beginning.</h2>
      <p className="mt-3 max-w-md leading-6 text-ui-text-secondary">Explore the existing product path and see where its supporting systems still need work.</p>
      <ol className="mt-8 space-y-0">
        <li className="flex gap-4 border-t border-ui-border py-5"><FileText className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Find relevant material</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">Review the sample incident documents and their context.</p></div></li>
        <li className="flex gap-4 border-t border-ui-border py-5"><Link2 className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Ask, then inspect</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">See how an answer presents sources. Live generation needs backend services.</p></div></li>
        <li className="flex gap-4 border-y border-ui-border py-5"><Network className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Explore relationships</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">Open the graph explorer; unavailable data is labeled as unavailable.</p></div></li>
      </ol>
      <p className="mt-6 text-sm leading-6 text-ui-text-secondary">The guided demo stays separate from your signed-in document workspace.</p>
    </section>
  </>;
}
