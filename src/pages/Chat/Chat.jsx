import { useEffect, useRef, useState } from 'react';
import { ArrowRight, BookOpen, ChevronRight, Copy, FileText, Loader2, MessageSquarePlus, RotateCcw, Send, X } from 'lucide-react';
import { chatService } from '../../services/chatService';
import './Chat.css';
import { useSession } from '../../context/SessionContext';
import WorkspaceChat from './WorkspaceChat';
import { Link } from 'react-router-dom';

const examples = [
  'Which documents describe our incident response process?',
  'What information is available about service dependencies?',
  'Summarize the evidence about access reviews.',
];
const makeId = () => globalThis.crypto?.randomUUID?.() ?? String(Date.now() + Math.random());

function Answer({ response, onSource }) {
  const sources = Array.isArray(response.sources) ? response.sources : [];
  return <section className="ask-answer" aria-label="Answer">
    <div className="ask-answer-heading"><span>CodeSmiths answer</span><span className="ask-answer-kind">Live API response</span></div>
    <div className="ask-answer-text">{response.answer || 'The service returned no answer text.'}</div>
    <div className="ask-evidence">
      <div className="ask-evidence-heading"><BookOpen size={16} aria-hidden="true" /><strong>Source references</strong><span>{sources.length}</span></div>
      {sources.length ? <div className="ask-source-list">{sources.map((source, index) => <button className="ask-source" key={`${source.document_id}-${index}`} type="button" onClick={() => onSource(source)}><span className="ask-source-index">{source.index ?? index + 1}</span><span className="ask-source-name">{source.document_id}</span><ChevronRight size={15} aria-hidden="true" /></button>)}</div> : <p className="ask-evidence-empty">The API returned no source references for this answer. Treat it as unverified.</p>}
      {sources.length > 0 && <p className="ask-evidence-note">This API provides document IDs without quoted passages or verification. Check the original documents before relying on this answer.</p>}
    </div>
  </section>;
}

export default function Chat() {
  const { account } = useSession();
  return account ? <WorkspaceChat /> : <DemoChat />;
}

function DemoChat() {
  const [conversations, setConversations] = useState(() => [{ id: makeId(), title: 'New inquiry', messages: [] }]);
  const [activeId, setActiveId] = useState(null);
  const [input, setInput] = useState('');
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const [selectedSource, setSelectedSource] = useState(null);
  const [inspectorOpen, setInspectorOpen] = useState(false);
  const inputRef = useRef(null);
  const endRef = useRef(null);
  const requestRef = useRef(null);
  const conversation = conversations.find((item) => item.id === activeId) || conversations[0];

  useEffect(() => { endRef.current?.scrollIntoView({ block: 'end' }); }, [conversation?.messages.length, pending]);
  useEffect(() => () => requestRef.current?.abort(), []);
  const updateConversation = (id, callback) => setConversations((current) => current.map((item) => item.id === id ? callback(item) : item));
  const newConversation = () => {
    requestRef.current?.abort();
    const id = makeId();
    setConversations((current) => [{ id, title: 'New inquiry', messages: [] }, ...current]);
    setActiveId(id); setInput(''); setError(''); setSelectedSource(null); setInspectorOpen(false); setPending(false);
    requestAnimationFrame(() => inputRef.current?.focus());
  };
  const send = async (event, retryText) => {
    event?.preventDefault?.();
    const query = (retryText ?? input).trim();
    if (!query || pending || !conversation) return;
    const id = conversation.id;
    const controller = new AbortController();
    requestRef.current = controller; setPending(true); setError('');
    if (!retryText) {
      updateConversation(id, (item) => ({ ...item, title: item.messages.length ? item.title : query.slice(0, 54), messages: [...item.messages, { id: makeId(), role: 'user', text: query }] }));
      setInput('');
    }
    try {
      const response = await chatService.sendMessage(query, controller.signal);
      updateConversation(id, (item) => ({ ...item, messages: [...item.messages, { id: makeId(), role: 'assistant', response }] }));
    } catch (cause) {
      if (cause.name !== 'AbortError') setError(cause.message || 'The request could not be completed. Try again.');
    } finally {
      if (requestRef.current === controller) { requestRef.current = null; setPending(false); }
    }
  };
  const selectSource = (source) => { setSelectedSource(source); setInspectorOpen(true); };
  const lastQuestion = [...(conversation?.messages || [])].reverse().find((message) => message.role === 'user')?.text;

  return <div className="ask-workspace">
    <aside className="ask-history" aria-label="Conversations in this visit">
      <div className="ask-history-top"><span>Inquiries</span><button type="button" className="ask-icon-button" onClick={newConversation} aria-label="New inquiry" title="New inquiry"><MessageSquarePlus size={18} /></button></div>
      <p className="ask-history-note">Stored only while this page is open.</p>
      <div className="ask-history-list">{conversations.map((item) => <button type="button" key={item.id} className={`ask-history-item ${item.id === conversation?.id ? 'is-active' : ''}`} onClick={() => { requestRef.current?.abort(); setPending(false); setActiveId(item.id); setError(''); setSelectedSource(null); setInspectorOpen(false); }}>{item.title}</button>)}</div>
    </aside>
    <div className="ask-main">
      <header className="ask-header"><div><div className="ask-eyebrow">KNOWLEDGE / ASK</div><h1>Explore your knowledge</h1><p>Explore the inquiry interface. Sign in to query your own sources.</p></div><button className="ask-new-mobile" type="button" onClick={newConversation}><MessageSquarePlus size={17} /> New</button></header>
      <p className="mx-6 mt-4 text-sm text-ui-text-secondary">Public demo · no documents are queried. <Link to="/login" className="text-ui-accent underline">Sign in to ask your workspace</Link>.</p>
      <div className="ask-thread" role="log" aria-label="Current inquiry" aria-live="polite">
        {!conversation?.messages.length && <div className="ask-empty"><span className="ask-empty-symbol"><BookOpen size={26} strokeWidth={1.6} /></span><h2>Start with a question</h2><p>This public demo does not generate answers or access documents. Sign in to create saved inquiries with inspectable source passages.</p><div className="ask-example-list">{examples.map((example) => <button type="button" key={example} onClick={() => { setInput(example); inputRef.current?.focus(); }}><span>{example}</span><ArrowRight size={17} /></button>)}</div></div>}
        {conversation?.messages.map((message) => message.role === 'user' ? <div className="ask-turn ask-user-turn" key={message.id}><span className="ask-turn-label">You asked</span><p>{message.text}</p></div> : <div className="ask-turn" key={message.id}><Answer response={message.response} onSource={selectSource} /></div>)}
        {pending && <div className="ask-processing" role="status"><Loader2 size={17} className="ask-spinner" /> Waiting for the knowledge service…</div>}
        {error && <div className="ask-error" role="alert"><strong>Answer unavailable</strong><p>{error}</p><button type="button" onClick={() => send(null, lastQuestion)} disabled={pending || !lastQuestion}><RotateCcw size={15} /> Retry question</button></div>}
        <div ref={endRef} />
      </div>
      <div className="ask-compose-wrap"><form className="ask-compose" onSubmit={send}><label htmlFor="ask-input">Ask a question</label><div className="ask-compose-row"><textarea id="ask-input" ref={inputRef} value={input} onChange={(event) => setInput(event.target.value)} onKeyDown={(event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); send(); } }} maxLength={2000} rows={2} placeholder="What would you like to understand?" disabled={pending} /><button type="submit" disabled={!input.trim() || pending} aria-label="Send question"><Send size={18} /></button></div><div className="ask-compose-footer"><span>Enter to ask · Shift+Enter for a new line</span><span>{input.length}/2000</span></div></form><p className="ask-safety-note">Public demonstration only. Sign in before entering questions about your documents.</p></div>
    </div>
    {inspectorOpen && <div className="ask-inspector-backdrop" onClick={() => setInspectorOpen(false)} />}
    <aside className={`ask-inspector ${inspectorOpen ? 'is-open' : ''}`} aria-label="Source inspector" aria-hidden={!inspectorOpen}>
      <div className="ask-inspector-header"><div><span className="ask-eyebrow">SOURCE REFERENCE</span><h2>Evidence inspector</h2></div><button type="button" className="ask-icon-button" onClick={() => setInspectorOpen(false)} aria-label="Close evidence inspector"><X size={19} /></button></div>
      {selectedSource && <div className="ask-inspector-body"><div className="ask-document-icon"><FileText size={22} /></div><span className="ask-field-label">Document ID</span><div className="ask-document-id">{selectedSource.document_id}</div><button className="ask-copy" type="button" onClick={() => navigator.clipboard?.writeText(selectedSource.document_id)}><Copy size={15} /> Copy ID</button><div className="ask-inspector-notice"><strong>Preview unavailable</strong><p>The Ask API returned this document ID, but no passage, document content, or citation location. Verify it in the source system before using the answer.</p></div></div>}
    </aside>
  </div>;
}

