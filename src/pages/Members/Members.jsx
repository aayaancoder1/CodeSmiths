import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Copy, UserPlus } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { workspaceRequest } from '../../services/workspaceApi';

export default function Members() {
  const { account } = useSession();
  const [members, setMembers] = useState(null);
  const [email, setEmail] = useState('');
  const [invitation, setInvitation] = useState(null);
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    if (!account?.is_owner) return undefined;
    const controller = new AbortController();
    workspaceRequest('/auth/members', { signal: controller.signal }).then(setMembers).catch(cause => { if (cause.name !== 'AbortError') setError(cause.message); });
    return () => controller.abort();
  }, [account]);
  const invite = async event => {
    event.preventDefault();
    if (pending) return;
    setPending(true); setError(''); setInvitation(null); setCopied(false);
    try { const created = await workspaceRequest('/auth/invitations', { method: 'POST', body: { email } }); setInvitation(created); setEmail(''); }
    catch (cause) { setError(cause.message); }
    finally { setPending(false); }
  };
  if (!account) return <section className="max-w-2xl"><h1 className="font-serif text-3xl">Workspace members</h1><p className="mt-4 text-sm text-ui-text-secondary">Sign in to manage a local workspace.</p><Link to="/login" className="mt-4 inline-block text-ui-accent underline">Sign in</Link></section>;
  if (!account.is_owner) return <section className="max-w-2xl"><h1 className="font-serif text-3xl">Workspace members</h1><p className="mt-4 text-sm text-ui-text-secondary">Only the workspace owner can create invitations or view the member list.</p><Link to="/dashboard" className="mt-4 inline-block text-ui-accent underline">Return to overview</Link></section>;
  return <section className="max-w-3xl text-ui-text-primary"><p className="text-xs font-semibold uppercase tracking-widest text-ui-accent">Workspace access</p><h1 className="mt-3 font-serif text-4xl tracking-tight">Members</h1><p className="mt-4 text-sm leading-7 text-ui-text-secondary">Owners can invite a member using a one-use code. The invited person sets their own password. Share the code privately; it expires after 24 hours.</p>
    {error && <p role="alert" className="mt-6 border-l-2 border-ui-warning-border pl-4 text-sm text-ui-text-secondary">{error}</p>}
    {members && <><form onSubmit={invite} className="mt-8 border-y border-ui-border py-6"><label className="block text-sm font-semibold">Member email<input value={email} onChange={event => setEmail(event.target.value)} type="email" required className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label><button type="submit" disabled={pending} className="mt-4 inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50"><UserPlus size={16}/>{pending ? 'Creating invitation…' : 'Create invitation'}</button></form>
      {invitation && <div role="status" className="mt-6 border border-ui-border bg-ui-surface p-5"><h2 className="font-semibold">Invitation created for {invitation.email}</h2><p className="mt-2 text-sm text-ui-text-secondary">Copy this code now. It is shown only once here. The member should choose “Have an invitation code?” on the sign-in page.</p><code className="mt-4 block break-all rounded-md bg-ui-surfaceHover p-3 text-sm">{invitation.invitation_code}</code><button type="button" onClick={async () => { try { await navigator.clipboard.writeText(invitation.invitation_code); setCopied(true); } catch { setError('Copy was unavailable. Select the code above and copy it manually.'); } }} className="mt-4 inline-flex min-h-11 items-center gap-2 text-sm text-ui-accent underline"><Copy size={16}/>{copied ? 'Copied' : 'Copy invitation code'}</button></div>}
      <h2 className="mt-10 text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Active members</h2><ul className="mt-4 divide-y divide-ui-border border-y border-ui-border">{members.map(member => <li key={member.user_id} className="flex min-h-14 flex-wrap items-center justify-between gap-2 py-3 text-sm"><span className="break-all">{member.email}</span><span className="text-xs text-ui-text-secondary">{member.is_owner ? 'Owner' : 'Member'}</span></li>)}</ul><p className="mt-6 text-xs leading-6 text-ui-text-secondary">Invitations do not grant access to existing documents. Document owners must grant access explicitly; workspace owners can review all documents.</p></>}
  </section>;
}
