import { createContext, useContext, useEffect, useState } from 'react';
import { setUnauthorizedHandler, workspaceRequest } from '../services/workspaceApi';

const SessionContext = createContext(null);
export function SessionProvider({ children }) {
  const [account, setAccount] = useState(null);
  const [notice, setNotice] = useState('');
  const [ready, setReady] = useState(false);
  useEffect(() => {
    let active = true;
    setUnauthorizedHandler(() => { setAccount(null); setNotice('Your session has expired. Sign in again to continue in your workspace.'); });
    workspaceRequest('/auth/me', { authenticated: false })
      .then(profile => { if (active) setAccount(profile); })
      .catch(() => {})
      .finally(() => { if (active) setReady(true); });
    return () => { active = false; setUnauthorizedHandler(() => {}); };
  }, []);
  const activate = async () => {
    const profile = await workspaceRequest('/auth/me');
    setAccount(profile); setNotice('');
  };
  const signIn = async (values, register = false) => {
    await workspaceRequest(`/auth/${register ? 'register' : 'login'}`, { method: 'POST', body: values, authenticated: false });
    await activate();
  };
  const acceptInvitation = async (values) => {
    await workspaceRequest('/auth/accept-invitation', { method: 'POST', body: values, authenticated: false });
    await activate();
  };
  const signOut = async () => {
    await workspaceRequest('/auth/logout', { method: 'POST' });
    setAccount(null); setNotice('');
  };
  const changePassword = async (currentPassword, newPassword) => {
    await workspaceRequest('/auth/change-password', { method: 'POST', body: { current_password: currentPassword, new_password: newPassword }, invalidateOnUnauthorized: false });
    setAccount(null); setNotice('');
  };
  return <SessionContext.Provider value={{ account, notice, signIn, acceptInvitation, signOut, changePassword }}>{ready ? children : <div role="status" className="flex min-h-screen items-center justify-center text-sm text-ui-text-secondary">Opening workspace…</div>}</SessionContext.Provider>;
}
export function useSession() { return useContext(SessionContext); }
