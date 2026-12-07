import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, ChevronRight, FileText, Loader2, MessageSquarePlus, RotateCcw, Send, Trash2, X } from 'lucide-react';
import { workspaceRequest } from '../../services/workspaceApi';
import './Chat.css';

const base = '/api/conversations';
const HISTORY_PAGE_SIZE = 50;
function ExecutionDetails({ telemetry }) {
  if (!telemetry || !Object.keys(telemetry).length) return null;
  return <details className="mt-5 border-t border-ui-border pt-4 text-xs text-ui-text-secondary"><summary className="cursor-pointer font-semibold text-ui-text-primary">Execution details</summary><dl className="mt-3 grid gap-2 sm:grid-cols-2"><div><dt>Authorized passages</dt><dd>{telemetry.source_count ?? 'Unavailable'}</dd></div><div><dt>Vector candidates</dt><dd>{telemetry.vector_count ?? 'Unavailable'}</dd></div><div><dt>Graph candidates</dt><dd>{telemetry.graph_count ?? 'Unavailable'} · {telemetry.graph_status || 'Unknown'}</dd></div><div><dt>Retrieval time</dt><dd>{typeof telemetry.retrieval_ms === 'number' ? `${telemetry.retrieval_ms} ms` : 'Unavailable'}</dd></div><div><dt>Model</dt><dd>{telemetry.model || 'Not called'}</dd></div><div><dt>Model time</dt><dd>{typeof telemetry.model_ms === 'number' ? `${telemetry.model_ms} ms` : 'Not measured'}</dd></div></dl><p className="mt-3">These are observed execution measurements, not a confidence score or private model reasoning.</p></details>;
}

export default function WorkspaceChat() {
  const [conversations, setConversations] = useState([]);
  const [historyMore, setHistoryMore] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [pending, setPending] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [failed, setFailed] = useState(null);
  const [selected, setSelected] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [more, setMore] = useState(false);
  const inputRef = useRef(null);
  const requestRef = useRef(null);
  const mounted = useRef(true);
  const activeRef = useRef(null);
  const lock = useRef(false);
  const endRef = useRef(null);
  const inspectorRef = useRef(null);
  useEffect(() => {
    if (!selected) return undefined;
    const previous = document.activeElement;
    inspectorRef.current?.querySelector('button')?.focus();
    const onKey = event => {
      if (event.key === 'Escape') setSelected(null);
      if (event.key !== 'Tab') return;
      const items = [...inspectorRef.current.querySelectorAll('button, summary')];
      const first = items[0], last = items.at(-1);
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last?.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
    };
    document.addEventListener('keydown', onKey);
    return () => { document.removeEventListener('keydown', onKey); previous?.focus?.(); };
  }, [selected]);
  const open = useCallback(async (id) => {
    if (lock.current) return;
    requestRef.current?.abort();
    const controller = new AbortController(); requestRef.current = controller;
    activeRef.current = id; setActiveId(id); setMessages([]); setSelected(null); setConfirmDelete(false); setFailed(null); setError(''); setLoading(true);
    try { const result = await workspaceRequest(`${base}/${id}/messages?limit=100`, { signal: controller.signal }); if (!controller.signal.aborted && mounted.current) { setMessages(result); setMore(result.length === 100); } }
    catch (cause) { if (cause.name !== 'AbortError' && mounted.current) setError(cause.message); }
    finally { if (!controller.signal.aborted && mounted.current) setLoading(false); }
  }, []);
  useEffect(() => {
    mounted.current = true;
    const controller = new AbortController();
    workspaceRequest(`${base}?limit=${HISTORY_PAGE_SIZE + 1}`, { signal: controller.signal }).then(items => { if (!mounted.current || controller.signal.aborted) return; setConversations(items.slice(0, HISTORY_PAGE_SIZE)); setHistoryMore(items.length > HISTORY_PAGE_SIZE); setLoading(false); if (items.length) open(items[0].id); }).catch(cause => { if (cause.name !== 'AbortError' && mounted.current) { setError(cause.message); setLoading(false); } });
    return () => { mounted.current = false; controller.abort(); requestRef.current?.abort(); };
  }, [open]);
  useEffect(() => { endRef.current?.scrollIntoView({ block: 'end' }); }, [messages.length, pending]);
  const fresh = () => { if (lock.current) return; requestRef.current?.abort(); activeRef.current = null; setActiveId(null); setMessages([]); setInput(''); setError(''); setFailed(null); setSelected(null); setLoading(false); setConfirmDelete(false); inputRef.current?.focus(); };
  const send = async (event, retry) => {
    event?.preventDefault();
    const query = (retry?.query ?? input).trim();
    if (!query || lock.current || loading) return;
    lock.current = true; setPending(true); setError(''); setFailed(null);
    const controller = new AbortController(); requestRef.current = controller;
    const request = retry || { query, request_id: crypto.randomUUID() };
    let id = activeRef.current;
    try {
      if (!id) {
        const created = await workspaceRequest(base, { method: 'POST', body: { title: query.slice(0,160) }, signal: controller.signal });
        if (!mounted.current) return;
        id = created.id; activeRef.current = id; setActiveId(id); setConversations(items => [created, ...items]);
      }
      const response = await workspaceRequest(`${base}/${id}/messages`, { method: 'POST', body: request, signal: controller.signal });
      if (!mounted.current) return;
      setMessages(items => { const ids = new Set(items.map(item => item.id)); return [...items, ...response.filter(item => !ids.has(item.id))].sort((a,b) => a.sequence-b.sequence); });
      setInput('');
    } catch (cause) { if (cause.name !== 'AbortError' && mounted.current) { setError(cause.message); setFailed(request); } }
    finally { lock.current = false; if (mounted.current) setPending(false); }
  };
  const remove = async () => {
    if (lock.current || !activeId) return;
    lock.current = true; setPending(true); setError('');
    try { await workspaceRequest(`${base}/${activeId}`, { method: 'DELETE' }); if (!mounted.current) return; setConversations(items => items.filter(item => item.id !== activeId)); lock.current = false; fresh(); }
    catch (cause) { if (mounted.current) setError(cause.message); }
    finally { lock.current = false; if (mounted.current) setPending(false); }
  };
  const loadMore = async () => {
    if (lock.current) return;
    lock.current = true; setLoading(true);
    try { const next = await workspaceRequest(`${base}/${activeId}/messages?after_sequence=${messages.at(-1)?.sequence || 0}&limit=100`); if (mounted.current) { setMessages(items => [...items,...next]); setMore(next.length === 100); } }
    catch (cause) { if (mounted.current) setError(cause.message); }
    finally { lock.current = false; if (mounted.current) setLoading(false); }
  };
  const loadMoreHistory = async () => {
    if (historyLoading || pending || !historyMore) return;
    setHistoryLoading(true);
    try {
      const next = await workspaceRequest(`${base}?limit=${HISTORY_PAGE_SIZE + 1}&offset=${conversations.length}`);
      if (mounted.current) {
        setConversations(items => [...items, ...next.slice(0, HISTORY_PAGE_SIZE).filter(item => !items.some(existing => existing.id === item.id))]);
        setHistoryMore(next.length > HISTORY_PAGE_SIZE);
      }
    } catch (cause) { if (mounted.current) setError(cause.message); }
    finally { if (mounted.current) setHistoryLoading(false); }
  };
  return <div className="ask-workspace">
    <aside className="ask-history" aria-label="Saved conversations"><div className="ask-history-top"><span>Inquiries</span><button type="button" className="ask-icon-button" onClick={fresh} disabled={pending} aria-label="New inquiry"><MessageSquarePlus size={18}/></button></div><p className="ask-history-note">Saved privately to your account. Browse older inquiries below.</p><div className="ask-history-list">{conversations.map(item => <button type="button" disabled={pending} key={item.id} onClick={() => open(item.id)} className={`ask-history-item ${activeId === item.id ? 'is-active' : ''}`}>{item.title}</button>)}</div>{historyMore && <button type="button" className="ask-copy" disabled={historyLoading || pending} onClick={loadMoreHistory}>{historyLoading ? 'Loading inquiries…' : 'Load older inquiries'}</button>}</aside>
    <div className="ask-main"><header className="ask-header"><div><h1>Explore your knowledge</h1><p>Ask questions grounded in the documents you can access.</p></div><button type="button" className="ask-new-mobile" onClick={fresh} disabled={pending}><MessageSquarePlus size={17}/>New</button></header>
      {conversations.length > 0 && <label className="workspace-conversation-select">Saved inquiry<select value={activeId || ''} onChange={event => event.target.value ? open(event.target.value) : fresh()} disabled={pending}><option value="">New inquiry</option>{conversations.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}</select></label>}
      {historyMore && <button type="button" className="workspace-conversation-more ask-copy" disabled={historyLoading || pending} onClick={loadMoreHistory}>{historyLoading ? 'Loading inquiries…' : 'Load older inquiries'}</button>}
      <div className="ask-thread" role="log" aria-label="Current inquiry" aria-live="polite">
        {loading && <p role="status">Loading saved messages…</p>}
        {!loading && !messages.length && <div className="ask-empty"><BookOpen size={26}/><h2>Start with your sources</h2><p>Upload a document, wait for indexing, then ask a question. If generation is unavailable, you can still inspect source passages.</p><Link to="/documents" className="text-ui-accent underline">Open documents and source search</Link></div>}
        {messages.map(message => message.role === 'user' ? <div className="ask-turn ask-user-turn" key={message.id}><span className="ask-turn-label">You asked</span><p>{message.content}</p></div> : <section className="ask-turn ask-answer" key={message.id} aria-label="Answer"><div className="ask-answer-heading"><span>CodeSmiths answer</span><span className="ask-answer-kind">{message.status === 'answered' ? 'Source-grounded response' : message.status === 'source_unavailable' ? 'Source access changed' : 'Insufficient evidence'}</span></div><div className="ask-answer-text">{message.content}</div>{message.citations?.length > 0 && <div className="ask-evidence"><div className="ask-evidence-heading"><BookOpen size={16}/><strong>Source passages</strong><span>{message.citations.length}</span></div>{message.citations.map((source,index) => <button type="button" className="ask-source" key={`${source.chunk_id}-${index}`} onClick={() => setSelected(source)}><span className="ask-source-index">{index+1}</span><span className="ask-source-name">{source.document_title}</span><ChevronRight size={15}/></button>)}<p className="ask-evidence-note">Quoted passages match stored source text. This does not independently verify every claim in the answer.</p></div>}<ExecutionDetails telemetry={message.telemetry}/></section>)}
        {more && <button type="button" disabled={loading || pending} onClick={loadMore} className="ask-copy">Load more messages</button>}
        {pending && <p className="ask-processing" role="status"><Loader2 size={17} className="ask-spinner"/>Waiting for the workspace service…</p>}
        {error && <div className="ask-error" role="alert"><strong>Request unavailable</strong><p>{error}</p>{failed && <button type="button" disabled={pending} onClick={() => send(null,failed)}><RotateCcw size={15}/>Retry question</button>}<Link to="/documents" className="block mt-3 underline">Inspect source passages</Link></div>}
        <div ref={endRef}/>
      </div>
      {activeId && <div className="workspace-conversation-delete">{confirmDelete ? <><span>Delete this saved inquiry and its messages?</span><button type="button" onClick={remove} disabled={pending}>Delete inquiry</button><button type="button" onClick={() => setConfirmDelete(false)} disabled={pending}>Cancel</button></> : <button type="button" onClick={() => setConfirmDelete(true)} disabled={pending}><Trash2 size={14}/>Delete inquiry</button>}</div>}
      <div className="ask-compose-wrap"><form className="ask-compose" onSubmit={send}><label htmlFor="workspace-question">Ask a question</label><div className="ask-compose-row"><textarea id="workspace-question" ref={inputRef} value={input} onChange={event => setInput(event.target.value)} onKeyDown={event => { if(event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); send(); } }} maxLength={2000} rows={2} disabled={pending || loading} placeholder="What would you like to understand?"/><button disabled={pending || loading || !input.trim()} aria-label="Send question"><Send size={18}/></button></div><div className="ask-compose-footer"><span>Enter to ask · Shift+Enter for a new line</span><span>{input.length}/2000</span></div></form><p className="ask-safety-note">Questions and answers are saved to your account. Review the sources before relying on an answer.</p></div>
    </div>
    {selected && <div className="ask-inspector-backdrop" onClick={() => setSelected(null)}/>}
    <aside ref={inspectorRef} className={`ask-inspector ${selected ? 'is-open' : ''}`} role="dialog" aria-modal={selected ? 'true' : undefined} aria-label="Source inspector" aria-hidden={!selected}><div className="ask-inspector-header"><h2>Evidence inspector</h2><button type="button" className="ask-icon-button" onClick={() => setSelected(null)} aria-label="Close evidence inspector"><X size={19}/></button></div>{selected && <div className="ask-inspector-body"><FileText size={22}/><h3 className="mt-4 font-semibold break-words">{selected.document_title}</h3><p className="mt-4 text-sm text-ui-text-secondary">Quoted evidence</p><blockquote className="mt-2 whitespace-pre-wrap break-words text-sm leading-7">{selected.quote}</blockquote><details className="mt-6 text-sm"><summary>Full source passage</summary><p className="mt-3 whitespace-pre-wrap break-words leading-7">{selected.excerpt}</p></details><p className="mt-4 text-xs text-ui-text-secondary">Characters {selected.start_offset}–{selected.end_offset}</p></div>}</aside>
  </div>;
}
