let accessToken = null;
let onUnauthorized = () => {};

export function setSessionToken(token) { accessToken = token; }
export function setUnauthorizedHandler(handler) { onUnauthorized = handler; }

export async function workspaceRequest(path, { method = 'GET', body, signal, authenticated = true } = {}) {
  if (authenticated && !accessToken) throw new Error('Sign in to access your workspace.');
  const headers = {};
  if (authenticated) headers.Authorization = `Bearer ${accessToken}`;
  const multipart = body instanceof FormData;
  if (body && !multipart) headers['Content-Type'] = 'application/json';
  let response;
  try {
    response = await fetch(`/api/backend${path}`, { method, headers, body: body ? (multipart ? body : JSON.stringify(body)) : undefined, signal });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('Cannot reach the workspace service. Check your connection and try again.');
  }
  if (response.status === 401 && authenticated) { accessToken = null; onUnauthorized(); }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const message = typeof data.detail === 'string' && response.status < 500 ? data.detail : ({ 401: 'Your session has expired. Sign in again.', 403: 'You do not have access to this resource.', 413: 'This file is too large.', 429: 'Too many requests. Wait a moment and try again.' }[response.status] || `The service could not complete this request (${response.status}). Try again.`);
    throw new Error(message);
  }
  return response.status === 204 ? null : response.json();
}

export const workspaceApi = {
  documents: (signal) => workspaceRequest('/documents?limit=100', { signal }),
  jobs: (signal) => workspaceRequest('/jobs/status?limit=100', { signal }),
  job: (id, signal) => workspaceRequest(`/jobs/${encodeURIComponent(id)}`, { signal }),
  retryJob: (id) => workspaceRequest(`/jobs/${encodeURIComponent(id)}/retry`, { method: 'POST' }),
  upload: (file, signal) => { const body = new FormData(); body.append('file', file); return workspaceRequest('/documents/upload', { method: 'POST', body, signal }); },
  replace: (id, file, signal) => { const body = new FormData(); body.append('file', file); return workspaceRequest(`/documents/${encodeURIComponent(id)}/versions`, { method: 'POST', body, signal }); },
  versions: (id, signal) => workspaceRequest(`/documents/${encodeURIComponent(id)}/versions`, { signal }),
  preview: (id, signal) => workspaceRequest(`/documents/${encodeURIComponent(id)}/preview`, { signal }),
  canEdit: (id, signal) => workspaceRequest('/permissions/check', { method: 'POST', body: { document_id: id, required_level: 'write' }, signal }),
  remove: (id) => workspaceRequest(`/documents/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  search: (query, signal) => workspaceRequest('/api/search', { method: 'POST', body: { query }, signal }),
};
