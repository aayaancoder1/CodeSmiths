import React, { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, FileText, Link2, Network } from 'lucide-react';
import { useSession } from '../../context/SessionContext';

export default function Login() {
  const { account, notice, signIn, acceptInvitation, changePassword } = useSession();
  const navigate = useNavigate();
  const [register, setRegister] = useState(false);
  const [invited, setInvited] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const emailRef = useRef(null);
  const PanelHeading = account ? 'h1' : 'h2';
  useEffect(() => { if (success && !account) emailRef.current?.focus(); }, [success, account]);
  const updatePassword = async (event) => {
    event.preventDefault();
    if (pending) return;
    const data = new FormData(event.currentTarget);
    setPending(true); setError('');
    try {
      await changePassword(data.get('current_password'), data.get('new_password'));
      setSuccess('Password changed. Sign in again with your new password.');
    } catch (cause) { setError(cause.message); }
    finally { setPending(false); }
  };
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
    {!account && <section className="max-w-2xl">
      <p className="mb-5 text-sm font-semibold text-ui-accent">Knowledge, with its evidence attached.</p>
      <h1 className="max-w-[16ch] font-serif text-4xl leading-[1.08] tracking-[-.035em] text-ui-text-primary sm:text-5xl lg:text-6xl">Follow an answer back to what your team knows.</h1>
      <p className="mt-7 max-w-[60ch] text-base leading-7 text-ui-text-secondary">CodeSmiths brings company documents and their relationships into one place to investigate incidents, trace context, and inspect the sources behind a response.</p>
      <div className="mt-9 flex flex-wrap gap-3"><Link to="/onboarding" className="inline-flex min-h-12 items-center gap-2 rounded-md bg-ui-accent px-5 font-semibold text-ui-accent-contrast no-underline hover:opacity-90">Take the guided tour <ArrowRight size={17}/></Link><Link to="/dashboard" className="inline-flex min-h-12 items-center rounded-md border border-ui-border px-5 font-medium text-ui-text-primary no-underline hover:bg-ui-surface-raised">Explore the demo</Link></div>
      <p className="mt-4 text-sm text-ui-text-secondary">Demo content is synthetic. No account or production data is used.</p>
    </section>}
    <section id="about-demo" className={account ? 'mx-auto w-full max-w-xl lg:col-span-2' : 'border-t border-ui-border pt-8 lg:border-l lg:border-t-0 lg:pl-10 lg:pt-0'} aria-labelledby={account ? undefined : 'demo-heading'}>
      <div className={account ? '' : 'mb-10 border-b border-ui-border pb-8'}>
        <PanelHeading className="font-serif text-2xl tracking-tight">{account ? 'Your workspace is open' : invited ? 'Join a workspace' : register ? 'Create a local workspace' : 'Sign in to your workspace'}</PanelHeading>
        {account ? <div><Link to="/documents" className="mt-4 inline-flex min-h-11 items-center gap-2 text-ui-accent">Continue to {account.workspace_name}<ArrowRight size={17}/></Link>
          <form onSubmit={updatePassword} className="mt-8 space-y-4 border-t border-ui-border pt-7">
            <h2 className="font-serif text-xl text-ui-text-primary">Change password</h2>
            <p className="text-sm leading-6 text-ui-text-secondary">You’ll be signed out on every device after changing it.</p>
            <label className="block text-sm font-medium">Current password<input name="current_password" type="password" required autoComplete="current-password" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>
            <label className="block text-sm font-medium">New password<input name="new_password" type="password" required minLength={12} maxLength={128} autoComplete="new-password" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>
            {error && <p role="alert" className="text-sm text-ui-danger">{error}</p>}
            <button disabled={pending} className="min-h-11 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50">{pending ? 'Updating…' : 'Change password'}</button>
          </form></div> : <form onSubmit={submit} className="mt-5 space-y-4">
          {register && <label className="block text-sm font-medium">Workspace name<input name="workspace_name" required minLength={2} maxLength={255} autoComplete="organization" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>}
          <label className="block text-sm font-medium">Email<input ref={emailRef} name="email" type="email" required autoComplete="username" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>
          <label className="block text-sm font-medium">Password<input name="password" type="password" required minLength={register || invited ? 12 : 1} maxLength={128} autoComplete={register || invited ? 'new-password' : 'current-password'} aria-describedby="password-hint" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>
          {invited && <label className="block text-sm font-medium">Invitation code<input name="invitation_code" required minLength={20} autoComplete="off" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label>}
          <p id="password-hint" className="text-sm leading-6 text-ui-text-secondary">{register || invited ? 'Use at least 12 characters. ' : ''}Your session stays active across refreshes until it expires or you sign out.</p>
          {(error || notice) && <p role="alert" className="text-sm text-ui-danger">{error || notice}</p>}
          {success && <p role="status" className="text-sm text-ui-accent">{success}</p>}
          <button disabled={pending} className="min-h-11 rounded-md bg-ui-accent px-5 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50">{pending ? 'Connecting…' : invited ? 'Join workspace' : register ? 'Create workspace' : 'Sign in'}</button>
          <button type="button" disabled={pending} onClick={() => { setRegister(value => invited ? false : !value); setInvited(false); setError(''); }} className="ml-3 min-h-11 text-sm text-ui-accent underline">{register || invited ? 'Already have an account?' : 'Create an account'}</button>
          {!register && <button type="button" disabled={pending} onClick={() => { setInvited(value => !value); setError(''); }} className="block min-h-11 text-sm text-ui-accent underline">{invited ? 'Back to sign in' : 'Have an invitation code?'}</button>}
        </form>}
      </div>
      {!account && <><h2 id="demo-heading" className="font-serif text-2xl tracking-tight">A question is the beginning.</h2>
      <p className="mt-3 max-w-md leading-6 text-ui-text-secondary">Start with sample documents, then follow a question through evidence and relationships.</p>
      <ol className="mt-8 space-y-0">
        <li className="flex gap-4 border-t border-ui-border py-5"><FileText className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Find relevant material</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">Review the sample incident documents and their context.</p></div></li>
        <li className="flex gap-4 border-t border-ui-border py-5"><Link2 className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Ask, then inspect</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">The tour is illustrative. Sign in and index a document to ask about real source passages.</p></div></li>
        <li className="flex gap-4 border-y border-ui-border py-5"><Network className="mt-1 shrink-0 text-ui-accent" size={21}/><div><b>Explore relationships</b><p className="mt-1 text-sm leading-6 text-ui-text-secondary">Open the graph explorer; unavailable data is labeled as unavailable.</p></div></li>
      </ol>
      <p className="mt-6 text-sm leading-6 text-ui-text-secondary">The guided demo stays separate from your signed-in document workspace.</p></>}
    </section>
  </>;
}
