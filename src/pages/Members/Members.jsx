import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Copy, UserPlus } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { workspaceRequest } from '../../services/workspaceApi';
import { workspaceApi } from '../../services/workspaceApi';

export default function Members() {
  const { account } = useSession();
  const [members, setMembers] = useState(null);
  const [email, setEmail] = useState('');
  const [invitation, setInvitation] = useState(null);
  const [pendingInvitations, setPendingInvitations] = useState([]);
  const [revokeCandidate, setRevokeCandidate] = useState(null);
  const [invitationNote, setInvitationNote] = useState('');
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  const [copied, setCopied] = useState(false);
  const [documents, setDocuments] = useState([]);
  const [documentId, setDocumentId] = useState('');
  const [grants, setGrants] = useState([]);
  const [memberId, setMemberId] = useState('');
  const [level, setLevel] = useState('read');
  const [permissionPending, setPermissionPending] = useState(false);
  const [permissionNote, setPermissionNote] = useState('');
  useEffect(() => {
    if (!account?.is_owner) return undefined;
    const controller = new AbortController();
    Promise.all([workspaceRequest('/auth/members', { signal: controller.signal }), workspaceApi.documents(controller.signal), workspaceRequest('/auth/invitations', { signal: controller.signal })])
      .then(([people, sources, pendingInvites]) => { setMembers(people); setDocuments(sources); setPendingInvitations(pendingInvites); setMemberId(people.find(person => !person.is_owner)?.user_id || ''); setDocumentId(sources[0]?.id || ''); })
      .catch(cause => { if (cause.name !== 'AbortError') setError(cause.message); });
    return () => controller.abort();
  }, [account]);
  useEffect(() => {
    if (!documentId) { setGrants([]); return undefined; }
    const controller = new AbortController();
    workspaceRequest(`/permissions?document_id=${encodeURIComponent(documentId)}`, { signal: controller.signal })
      .then(setGrants).catch(cause => { if (cause.name !== 'AbortError') setError(cause.message); });
    return () => controller.abort();
  }, [documentId]);
  const refreshGrants = async id => setGrants(await workspaceRequest(`/permissions?document_id=${encodeURIComponent(id)}`));
  const grantAccess = async event => {
    event.preventDefault(); if (!documentId || !memberId || permissionPending) return;
    setPermissionPending(true); setError(''); setPermissionNote('');
    try { await workspaceRequest(`/permissions/grant?document_id=${encodeURIComponent(documentId)}`, { method: 'POST', body: { principal_type: 'user', principal_id: memberId, level } }); await refreshGrants(documentId); setPermissionNote('Document access granted.'); }
    catch (cause) { setError(cause.message); }
    finally { setPermissionPending(false); }
  };
  const revokeAccess = async id => {
    if (permissionPending) return;
    setPermissionPending(true); setError(''); setPermissionNote('');
    try { await workspaceRequest(`/permissions/revoke?permission_id=${encodeURIComponent(id)}`, { method: 'POST' }); await refreshGrants(documentId); setPermissionNote('Document access revoked.'); }
    catch (cause) { setError(cause.message); }
    finally { setPermissionPending(false); }
  };
  const invite = async event => {
    event.preventDefault();
    if (pending) return;
    setPending(true); setError(''); setInvitation(null); setInvitationNote(''); setCopied(false);
    try { const created = await workspaceRequest('/auth/invitations', { method: 'POST', body: { email } }); setInvitation(created); setPendingInvitations(await workspaceRequest('/auth/invitations')); setEmail(''); }
    catch (cause) { setError(cause.message); }
    finally { setPending(false); }
  };
  const revokeInvitation = async id => {
    if (pending) return;
    setPending(true); setError('');
    try { await workspaceRequest(`/auth/invitations/${encodeURIComponent(id)}`, { method: 'DELETE' }); setPendingInvitations(items => items.filter(item => item.id !== id)); if (invitation?.id === id) setInvitation(null); setRevokeCandidate(null); setInvitationNote('Invitation revoked. The code can no longer be used.'); }
    catch (cause) { setError(cause.message); }
    finally { setPending(false); }
  };
  if (!account) return <section className="max-w-2xl"><h1 className="font-serif text-3xl">Workspace members</h1><p className="mt-4 text-sm text-ui-text-secondary">Sign in to manage a local workspace.</p><Link to="/login" className="mt-4 inline-block text-ui-accent underline">Sign in</Link></section>;
  if (!account.is_owner) return <section className="max-w-2xl"><h1 className="font-serif text-3xl">Workspace members</h1><p className="mt-4 text-sm text-ui-text-secondary">Only the workspace owner can create invitations or view the member list.</p><Link to="/dashboard" className="mt-4 inline-block text-ui-accent underline">Return to overview</Link></section>;
  return <section className="max-w-3xl text-ui-text-primary"><p className="text-xs font-semibold uppercase tracking-widest text-ui-accent">Workspace access</p><h1 className="mt-3 font-serif text-4xl tracking-tight">Members</h1><p className="mt-4 text-sm leading-7 text-ui-text-secondary">Owners can invite a member using a one-use code. The invited person sets their own password. Share the code privately; it expires after 24 hours. Creating another code for the same email revokes the earlier one.</p>
    {error && <p role="alert" className="mt-6 border-l-2 border-ui-warning-border pl-4 text-sm text-ui-text-secondary">{error}</p>}
    {members && <><form onSubmit={invite} className="mt-8 border-y border-ui-border py-6"><label className="block text-sm font-semibold">Member email<input value={email} onChange={event => setEmail(event.target.value)} type="email" required className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base" /></label><button type="submit" disabled={pending} className="mt-4 inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50"><UserPlus size={16}/>{pending ? 'Creating invitation…' : 'Create invitation'}</button></form>
      {invitation && <div role="status" className="mt-6 border border-ui-border bg-ui-surface p-5"><h2 className="font-semibold">Invitation created for {invitation.email}</h2><p className="mt-2 text-sm text-ui-text-secondary">Copy this code now. It is shown only once here. The member should choose “Have an invitation code?” on the sign-in page.</p><code className="mt-4 block break-all rounded-md bg-ui-surfaceHover p-3 text-sm">{invitation.invitation_code}</code><button type="button" onClick={async () => { try { await navigator.clipboard.writeText(invitation.invitation_code); setCopied(true); } catch { setError('Copy was unavailable. Select the code above and copy it manually.'); } }} className="mt-4 inline-flex min-h-11 items-center gap-2 text-sm text-ui-accent underline"><Copy size={16}/>{copied ? 'Copied' : 'Copy invitation code'}</button></div>}
      {pendingInvitations.length > 0 && <section className="mt-8" aria-label="Pending invitations"><h2 className="text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Pending invitations</h2><ul className="mt-3 divide-y divide-ui-border border-y border-ui-border">{pendingInvitations.map(item => <li key={item.id} className="flex min-h-14 flex-wrap items-center justify-between gap-3 py-3 text-sm"><span className="min-w-0"><span className="block break-all">{item.email}</span><span className="mt-1 block text-xs text-ui-text-secondary">Expires {new Date(item.expires_at).toLocaleString()}</span></span>{revokeCandidate === item.id ? <span className="flex gap-3"><button type="button" disabled={pending} onClick={() => revokeInvitation(item.id)} className="min-h-11 text-ui-danger underline">Confirm revoke</button><button type="button" onClick={() => setRevokeCandidate(null)} className="min-h-11 underline">Cancel</button></span> : <button type="button" disabled={pending} onClick={() => setRevokeCandidate(item.id)} className="min-h-11 text-ui-danger underline">Revoke</button>}</li>)}</ul></section>}
      {invitationNote && <p role="status" className="mt-4 text-sm text-ui-accent">{invitationNote}</p>}
      <h2 className="mt-10 text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Active members</h2><ul className="mt-4 divide-y divide-ui-border border-y border-ui-border">{members.map(member => <li key={member.user_id} className="flex min-h-14 flex-wrap items-center justify-between gap-2 py-3 text-sm"><span className="break-all">{member.email}</span><span className="text-xs text-ui-text-secondary">{member.is_owner ? 'Owner' : 'Member'}</span></li>)}</ul><p className="mt-6 text-xs leading-6 text-ui-text-secondary">Invitations do not grant access to existing documents. Document owners must grant access explicitly; workspace owners can review all documents.</p>
      <section className="mt-10 border-t border-ui-border pt-7"><h2 className="text-xs font-semibold uppercase tracking-widest text-ui-text-secondary">Document access</h2>{documents.length === 0 ? <p className="mt-4 text-sm text-ui-text-secondary">Upload a document before granting access.</p> : <><label className="mt-5 block text-sm font-semibold">Document<select value={documentId} onChange={event => { setDocumentId(event.target.value); setPermissionNote(''); }} className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base">{documents.map(doc => <option key={doc.id} value={doc.id}>{doc.title}</option>)}</select></label><form onSubmit={grantAccess} className="mt-5 grid gap-3 sm:grid-cols-[minmax(0,1fr)_130px_auto] sm:items-end"><label className="text-sm font-semibold">Member<select value={memberId} onChange={event => setMemberId(event.target.value)} required className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base"><option value="">Choose a member</option>{members.filter(member => !member.is_owner).map(member => <option key={member.user_id} value={member.user_id}>{member.email}</option>)}</select></label><label className="text-sm font-semibold">Access<select value={level} onChange={event => setLevel(event.target.value)} className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base"><option value="read">Read</option><option value="write">Write</option><option value="admin">Manage</option></select></label><button type="submit" disabled={permissionPending || !memberId} className="min-h-11 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50">Grant access</button></form><p className="mt-3 text-xs text-ui-text-secondary">Granting another rule does not replace an existing one. Revoke an old rule below when changing access.</p>{permissionNote && <p role="status" className="mt-4 text-sm text-ui-accent">{permissionNote}</p>}<h3 className="mt-7 text-sm font-semibold">Current rules</h3><ul className="mt-3 divide-y divide-ui-border border-y border-ui-border">{grants.map(grant => <li key={grant.id} className="flex min-h-14 flex-wrap items-center justify-between gap-3 py-3 text-sm"><span className="min-w-0 break-all">{members.find(member => member.user_id === grant.user_id)?.email || 'Group or former member'} · {grant.level}</span><button type="button" onClick={() => revokeAccess(grant.id)} disabled={permissionPending || grant.user_id === account.user_id} className="min-h-11 text-ui-danger underline disabled:opacity-40">Revoke</button></li>)}</ul></>}</section></>}
  </section>;
}
