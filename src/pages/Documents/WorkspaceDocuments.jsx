import { useCallback, useEffect, useRef, useState } from 'react';
import { FileText, RefreshCw, Search, Upload, X } from 'lucide-react';
import { workspaceApi } from '../../services/workspaceApi';

const PAGE_SIZE = 25;

export default function WorkspaceDocuments() {
  const [documents, setDocuments] = useState([]);
  const [page, setPage] = useState(0);
  const [hasNext, setHasNext] = useState(false);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [uploading, setUploading] = useState(false);
  const [uploadNote, setUploadNote] = useState('');
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [searching, setSearching] = useState(false);
  const [selected, setSelected] = useState(null);
  const selectedId = selected?.id;
  const selectedVersion = selected?.current_version;
  const [detail, setDetail] = useState(null);
  const [replacing, setReplacing] = useState(false);
  const [retrying, setRetrying] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const fileRef = useRef(null);
  const active = useRef(true);
  const searchRef = useRef(null);
  const uploadRef = useRef(null);
  const uploadJobRef = useRef(null);
  useEffect(() => {
    if (!selectedId) { setDetail(null); return undefined; }
    const controller = new AbortController();
    setDetail({ loading: true });
    Promise.all([workspaceApi.preview(selectedId, controller.signal), workspaceApi.versions(selectedId, controller.signal), workspaceApi.canEdit(selectedId, controller.signal)])
      .then(([preview, versions, access]) => { if (!controller.signal.aborted) setDetail({ preview, versions, canEdit: access.allowed }); })
      .catch(error => { if (!controller.signal.aborted) setDetail({ error: error.message }); });
    return () => controller.abort();
  }, [selectedId, selectedVersion]);
  const load = useCallback(async (signal, quiet = false) => {
    if (!quiet) setLoading(true);
    try {
      const [docs, processing] = await Promise.all([workspaceApi.documents(signal, page * PAGE_SIZE, PAGE_SIZE + 1), workspaceApi.jobs(signal)]);
      if (signal?.aborted || !active.current) return;
      if (page > 0 && docs.length === 0) { setPage(page - 1); return; }
      setDocuments(docs.slice(0, PAGE_SIZE)); setHasNext(docs.length > PAGE_SIZE); setJobs(processing); setError('');
      const uploadedJob = processing.find(job => job.id === uploadJobRef.current);
      if (uploadedJob?.status === 'completed') { setUploadNote('Document indexed and ready to search.'); uploadJobRef.current = null; }
      if (uploadedJob?.status === 'failed') { setUploadNote('Document uploaded, but indexing failed. Open its details to retry.'); uploadJobRef.current = null; }
    } catch (cause) { if (cause.name !== 'AbortError' && active.current) setError(cause.message); }
    finally { if (active.current && !signal?.aborted) setLoading(false); }
  }, [page]);
  useEffect(() => {
    active.current = true;
    return () => { active.current = false; searchRef.current?.abort(); uploadRef.current?.abort(); };
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal);
    const timer = setInterval(() => { if (!document.hidden) load(controller.signal, true); }, 5000);
    return () => { controller.abort(); clearInterval(timer); };
  }, [load]);
  const upload = async (event) => {
    const file = event.target.files?.[0];
    if (!file || uploading) return;
    setError(''); setUploadNote('');
    if (!/\.(pdf|docx|txt|md)$/i.test(file.name) || file.size > 10 * 1024 * 1024 || file.size === 0) {
      setError('Choose a non-empty PDF, DOCX, TXT, or Markdown file up to 10 MB.'); event.target.value = ''; return;
    }
    const controller = new AbortController(); uploadRef.current = controller; setUploading(true);
    try {
      const result = await workspaceApi.upload(file, controller.signal);
      if (!active.current) return;
      setSelected(null); setPage(0);
      uploadJobRef.current = result.indexing_job_id;
      setUploadNote(`“${result.title}” uploaded. Indexing is ${result.indexing_status || 'pending'}; upload alone does not mean it is searchable.`);
      await load(controller.signal, true);
    } catch (cause) { if (cause.name !== 'AbortError' && active.current) setError(cause.message); }
    finally { if (active.current) { setUploading(false); if (fileRef.current) fileRef.current.value = ''; } }
  };
  const search = async (event) => {
    event.preventDefault();
    if (!query.trim() || searching) return;
    searchRef.current?.abort(); const controller = new AbortController(); searchRef.current = controller;
    setSearching(true); setError(''); setSelected(null);
    try { const data = await workspaceApi.search(query.trim(), controller.signal); if (active.current) setResults(Array.isArray(data) ? data : data.results || []); }
    catch (cause) { if (cause.name !== 'AbortError' && active.current) setError(cause.message); }
    finally { if (active.current) setSearching(false); }
  };
  const replace = async (event) => {
    const file = event.target.files?.[0];
    if (!file || !selected || replacing) return;
    event.target.value = '';
    if (!/\.(pdf|docx|txt|md)$/i.test(file.name) || file.size > 10 * 1024 * 1024 || file.size === 0) { setError('Choose a non-empty PDF, DOCX, TXT, or Markdown file up to 10 MB.'); return; }
    setReplacing(true); setError('');
    try {
      const result = await workspaceApi.replace(selected.id, file);
      if (!active.current) return;
      uploadJobRef.current = result.indexing_job_id;
      setSelected(item => ({ ...item, current_version: result.version }));
      setUploadNote(`Version ${result.version} uploaded. Check its indexing status below; prior source passages are no longer searchable.`);
      await load(undefined, true);
    } catch (cause) { if (active.current) setError(cause.message); }
    finally { if (active.current) setReplacing(false); }
  };
  const jobFor = (id) => jobs.filter(job => job.document_id === id && job.job_type === 'document_index').sort((a, b) => b.created_at.localeCompare(a.created_at))[0];
  const retry = async () => {
    const job = selected && jobFor(selected.id);
    if (!job || job.status !== 'failed' || retrying) return;
    setRetrying(true); setError('');
    try { await workspaceApi.retryJob(job.id); if (active.current) { setUploadNote('Indexing retry queued. Status will refresh below.'); await load(undefined, true); } }
    catch (cause) { if (active.current) setError(cause.message); }
    finally { if (active.current) setRetrying(false); }
  };
  const remove = async () => {
    if (!selected || deleting || !detail?.canEdit) return;
    setDeleting(true); setError('');
    try { await workspaceApi.remove(selected.id); if (active.current) { setSelected(null); setConfirmDelete(false); setUploadNote('Document deleted. Its passages and relationships are no longer available.'); setResults(null); await load(undefined, true); } }
    catch (cause) { if (active.current) setError(cause.message); }
    finally { if (active.current) setDeleting(false); }
  };
  return <>
    <div className="workspace-document-actions">
      <div><label className="workspace-upload"><Upload size={17}/><span>{uploading ? 'Uploading…' : 'Upload document'}</span><input ref={fileRef} type="file" accept=".pdf,.docx,.txt,.md" onChange={upload} disabled={uploading} aria-label="Upload document" /></label><p>PDF, DOCX, TXT, Markdown · up to 10 MB</p></div>
      <button type="button" onClick={() => load()} disabled={loading} className="workspace-refresh"><RefreshCw size={16}/>Refresh</button>
    </div>
    {uploadNote && <p className="workspace-message" role="status">{uploadNote}</p>}
    {error && <div className="workspace-message" role="alert"><strong>Request could not be completed</strong><p>{error}</p></div>}
    <form onSubmit={search} className="workspace-source-search"><label htmlFor="source-query">Search source passages</label><div><input id="source-query" value={query} onChange={event => setQuery(event.target.value)} maxLength={2000} placeholder="Find evidence in your indexed documents" required/><button disabled={searching || !query.trim()}><Search size={16}/>{searching ? 'Searching…' : 'Search'}</button></div><p>Results include only documents you can access. Indexing must complete before a source appears.</p></form>
    {results !== null && <section className="workspace-results" aria-label="Source search results"><div className="flex items-center justify-between gap-3"><h2>{results.length} source passages</h2><button onClick={() => setResults(null)} type="button">Clear results</button></div>{results.length === 0 ? <p>No matching passages. Try another phrase or check the document’s indexing status.</p> : results.map((result, index) => <article key={`${result.chunk_id}-${index}`}><h3><FileText size={16}/>{result.document_title || result.document_id}</h3><blockquote>{result.text}</blockquote><p>Characters {result.start_offset}–{result.end_offset} · Source passage, not a generated answer</p></article>)}</section>}
    <div className="documents-layout"><section className="documents-list-section" aria-label="Workspace documents"><div className="documents-toolbar"><div><h2>Your documents</h2><p>Browse accessible documents, 25 per page. Processing status refreshes every five seconds.</p></div></div>
      {loading ? <p role="status">Loading documents…</p> : documents.length === 0 ? <div className="documents-no-results">No documents yet. Upload a file to start building your knowledge library.</div> : <div className="documents-table-wrap"><table className="documents-table"><thead><tr><th>Document</th><th>Version</th><th>Indexing</th><th>Updated</th></tr></thead><tbody>{documents.map(doc => <tr key={doc.id}><td><button type="button" onClick={() => setSelected(doc)}><FileText size={17}/>{doc.title}</button></td><td>{doc.current_version}</td><td>{jobFor(doc.id)?.status || 'Status unavailable'}</td><td>{new Date(doc.updated_at).toLocaleDateString()}</td></tr>)}</tbody></table></div>}
      <nav className="flex items-center justify-end gap-3 px-5 py-4 text-sm md:px-9" aria-label="Document pages"><button type="button" className="workspace-refresh" disabled={page === 0 || loading} onClick={() => { setSelected(null); setPage(value => value - 1); }}>Previous</button><span aria-live="polite">Page {page + 1}</span><button type="button" className="workspace-refresh" disabled={!hasNext || loading} onClick={() => { setSelected(null); setPage(value => value + 1); }}>Next</button></nav>
    </section>{selected && <aside className="documents-detail" aria-label="Document details"><div className="documents-detail-top"><strong>Document details</strong><button type="button" onClick={() => { setSelected(null); setConfirmDelete(false); }} aria-label="Close document details"><X size={18}/></button></div><h2>{selected.title}</h2><dl><div><dt>Original file</dt><dd>{selected.original_filename || 'Unavailable'}</dd></div><div><dt>Version</dt><dd>{selected.current_version}</dd></div><div><dt>Indexing</dt><dd>{jobFor(selected.id)?.status || 'Status unavailable'}</dd></div></dl>{jobFor(selected.id)?.error_message && <p role="status">{jobFor(selected.id).error_message}</p>}{detail?.canEdit && jobFor(selected.id)?.status === 'failed' && <button type="button" onClick={retry} disabled={retrying} className="workspace-refresh mb-5"><RefreshCw size={16}/>{retrying ? 'Queuing retry…' : 'Retry indexing'}</button>}{detail?.loading && <p role="status">Loading document preview…</p>}{detail?.error && <p role="alert">{detail.error}</p>}{detail?.preview && <section><h3 className="text-sm font-semibold">Current text preview</h3><pre className="mt-3 max-h-72 overflow-auto whitespace-pre-wrap break-words rounded-md bg-ui-surfaceHover p-3 text-xs leading-6">{detail.preview.text}</pre>{detail.preview.truncated && <p>Preview shows the first 20,000 characters.</p>}</section>}{detail?.versions && <section className="mt-6"><h3 className="text-sm font-semibold">Version history</h3><ol className="mt-3 space-y-2 text-xs text-ui-text-secondary">{detail.versions.map(version => <li key={version.version}>Version {version.version} · {version.is_active ? 'Current' : 'Superseded'} · {version.word_count} words</li>)}</ol></section>}{detail?.canEdit && <><label className="workspace-upload mt-6"><Upload size={16}/><span>{replacing ? 'Replacing…' : 'Upload new version'}</span><input type="file" accept=".pdf,.docx,.txt,.md" onChange={replace} disabled={replacing} aria-label="Upload new version" /></label><p>New versions replace searchable passages after indexing.</p><div className="mt-5 border-t border-ui-border pt-5">{confirmDelete ? <><p className="text-sm">Delete this document and remove its searchable evidence?</p><div className="mt-3 flex gap-4"><button type="button" onClick={remove} disabled={deleting} className="min-h-11 text-sm font-semibold text-ui-danger underline">{deleting ? 'Deleting…' : 'Delete document'}</button><button type="button" onClick={() => setConfirmDelete(false)} className="min-h-11 text-sm underline">Cancel</button></div></> : <button type="button" onClick={() => setConfirmDelete(true)} className="min-h-11 text-sm text-ui-danger underline">Delete document</button>}</div></>}</aside>}</div>
  </>;
}
