import { createContext, useContext, useEffect, useState } from 'react';
import { setSessionToken, setUnauthorizedHandler, workspaceRequest } from '../services/workspaceApi';

const SessionContext = createContext(null);
export function SessionProvider({ children }) {
  const [account, setAccount] = useState(null);
  const [notice, setNotice] = useState('');
  useEffect(() => {
    setUnauthorizedHandler(() => { setAccount(null); setNotice('Your session has expired. Sign in again to continue in your workspace.'); });
    return () => setUnauthorizedHandler(() => {});
  }, []);
  const activate = async (token) => {
    setSessionToken(token.access_token);
    try { const profile = await workspaceRequest('/auth/me'); setAccount(profile); setNotice(''); }
    catch (error) { setSessionToken(null); throw error; }
  };
  const signIn = async (values, register = false) => {
    const token = await workspaceRequest(`/auth/${register ? 'register' : 'login'}`, { method: 'POST', body: values, authenticated: false });
    await activate(token);
  };
  const acceptInvitation = async (values) => {
    const token = await workspaceRequest('/auth/accept-invitation', { method: 'POST', body: values, authenticated: false });
    await activate(token);
  };
  const signOut = async () => {
    await workspaceRequest('/auth/logout', { method: 'POST' });
    setSessionToken(null); setAccount(null); setNotice('');
  };
  return <SessionContext.Provider value={{ account, notice, signIn, acceptInvitation, signOut }}>{children}</SessionContext.Provider>;
}
export function useSession() { return useContext(SessionContext); }
