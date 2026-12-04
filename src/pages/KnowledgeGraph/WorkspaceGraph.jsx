import { useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileText, List, Network, RotateCcw, Search } from 'lucide-react';
import { workspaceRequest } from '../../services/workspaceApi';

export default function WorkspaceGraph() {
  const [graph, setGraph] = useState({ nodes: [], edges: [] });
  const [query, setQuery] = useState('');
  const [submitted, setSubmitted] = useState('');
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [mode, setMode] = useState('map');
  const requestRef = useRef(null);
  const mounted = useRef(true);
  const load = async (value = '') => {
    requestRef.current?.abort();
    const controller = new AbortController(); requestRef.current = controller;
    setLoading(true); setError(''); setSelected(null); setGraph({ nodes: [], edges: [] }); setSubmitted(value);
    try {
      const result = await workspaceRequest(`/api/graph?query=${encodeURIComponent(value)}`, { signal: controller.signal });
      if (!mounted.current || controller.signal.aborted) return;
      if (!Array.isArray(result.nodes) || !Array.isArray(result.edges)) throw new Error('The graph service returned an unexpected response.');
      setGraph(result); setSelected(result.nodes[0]?.id || null);
      if (result.nodes.length > 12) setMode('list');
    } catch (cause) { if (cause.name !== 'AbortError' && mounted.current) setError(cause.message); }
    finally { if (!controller.signal.aborted && mounted.current) setLoading(false); }
  };
  useEffect(() => { mounted.current = true; load(); return () => { mounted.current = false; requestRef.current?.abort(); }; }, []);
  const visible = useMemo(() => graph.nodes.slice(0,12).map((node,index,array) => ({ ...node, x: 310 + 220 * Math.cos((index / array.length) * Math.PI * 2 - Math.PI / 2), y: 210 + 140 * Math.sin((index / array.length) * Math.PI * 2 - Math.PI / 2) })), [graph.nodes]);
  const positions = Object.fromEntries(visible.map(node => [node.id,node]));
  const focus = graph.nodes.find(node => node.id === selected);
  const edges = graph.edges.filter(edge => edge.source === selected || edge.target === selected);
  const label = id => graph.nodes.find(node => node.id === id)?.label || id;
  return <section className="space-y-6 text-ui-text-primary" aria-labelledby="live-graph-title">
    <header className="max-w-3xl"><h1 id="live-graph-title" className="text-3xl font-semibold tracking-tight">Knowledge graph</h1><p className="mt-3 text-sm leading-6 text-ui-text-secondary">Explore relationships extracted from documents you can access. Each connection includes its supporting quote and document version.</p></header>
    <form onSubmit={event => { event.preventDefault(); load(query.trim()); }} className="flex flex-wrap items-end gap-3"><label className="block min-w-0 flex-1 text-sm font-medium">Find relationships<input value={query} maxLength={200} onChange={event => setQuery(event.target.value)} placeholder="Search an entity, such as Payment Service" className="mt-2 block min-h-11 w-full rounded-md border border-ui-border bg-ui-surface px-3 text-base"/></label><button type="submit" disabled={loading} className="inline-flex min-h-11 items-center gap-2 rounded-md bg-ui-accent px-4 text-sm font-semibold text-ui-accent-contrast disabled:opacity-50"><Search size={16}/>Search graph</button><button type="button" onClick={() => load(submitted)} disabled={loading} className="inline-flex min-h-11 items-center gap-2 rounded-md border border-ui-border px-3 text-sm disabled:opacity-50"><RotateCcw size={16}/>Refresh</button></form>
    {loading && <p role="status" className="text-sm text-ui-text-secondary">Loading authorized relationships…</p>}
    {error && <div role="alert" className="rounded-lg border border-ui-border bg-ui-surface p-5"><h2 className="font-semibold">Graph unavailable</h2><p className="mt-2 text-sm leading-6 text-ui-text-secondary">{error} Refresh to try again. Your document library remains available.</p><Link to="/documents" className="mt-3 inline-block text-sm text-ui-accent underline">Open documents</Link></div>}
    {!loading && !error && graph.nodes.length === 0 && <div className="rounded-lg border border-ui-border bg-ui-surface px-6 py-12 text-center"><Network size={30} className="mx-auto text-ui-accent"/><h2 className="mt-4 text-xl font-semibold">No supported relationships found</h2><p className="mx-auto mt-3 max-w-lg text-sm leading-6 text-ui-text-secondary">{submitted ? 'Try another entity or clear the search. ' : ''}Documents must finish indexing and contain explicit supported relationships. An empty graph does not mean your library has no useful information.</p><Link to="/documents" className="mt-5 inline-block text-sm text-ui-accent underline">Review documents and processing status</Link></div>}
    {!loading && !error && graph.nodes.length > 0 && <>
      <div className="flex flex-wrap items-center justify-between gap-3"><p className="text-sm text-ui-text-secondary">{graph.nodes.length} entities · {graph.edges.length} supported connections · up to 30 returned</p><div className="inline-flex rounded-lg border border-ui-border bg-ui-surface p-1" aria-label="Graph view"><button type="button" aria-pressed={mode === 'map'} onClick={() => setMode('map')} className={`inline-flex min-h-10 items-center gap-2 rounded px-3 text-sm ${mode === 'map' ? 'bg-ui-surfaceHover font-semibold' : ''}`}><Network size={16}/>Map</button><button type="button" aria-pressed={mode === 'list'} onClick={() => setMode('list')} className={`inline-flex min-h-10 items-center gap-2 rounded px-3 text-sm ${mode === 'list' ? 'bg-ui-surfaceHover font-semibold' : ''}`}><List size={16}/>List</button></div></div>
      <div className="grid min-w-0 gap-5 lg:grid-cols-[minmax(0,1fr)_320px]"><div className="min-w-0 overflow-hidden rounded-xl border border-ui-border bg-ui-surface">
        {mode === 'map' && <div className="overflow-x-auto bg-ui-bg p-4"><svg viewBox="0 0 620 420" className="mx-auto min-w-[540px] max-w-[800px]" aria-hidden="true">{graph.edges.filter(edge => positions[edge.source] && positions[edge.target]).map((edge,index) => <line key={index} x1={positions[edge.source].x} y1={positions[edge.source].y} x2={positions[edge.target].x} y2={positions[edge.target].y} stroke="rgb(var(--ui-border-hover))" strokeWidth="2"/>)}{visible.map(node => <g key={node.id}><circle cx={node.x} cy={node.y} r={25} fill={selected === node.id ? 'rgb(var(--ui-accent))' : 'rgb(var(--ui-surface))'} stroke="rgb(var(--ui-accent))" strokeWidth="2"/><text x={node.x} y={node.y+42} textAnchor="middle" fontSize="12" fill="rgb(var(--ui-text-primary))">{node.label.length > 23 ? `${node.label.slice(0,21)}…` : node.label}</text></g>)}</svg><p className="mt-2 text-xs text-ui-text-secondary">{graph.nodes.length > 12 ? 'Map shows the first 12 entities. ' : ''}Choose an entity below to inspect its full name and source evidence.</p></div>}
        <div className="border-t border-ui-border p-4"><h2 className="mb-3 text-sm font-semibold">Entities</h2><div className="grid gap-2 sm:grid-cols-2">{graph.nodes.map(node => <button key={node.id} type="button" aria-pressed={selected === node.id} onClick={() => setSelected(node.id)} className={`min-h-11 min-w-0 break-words rounded-md px-3 py-2 text-left text-sm hover:bg-ui-surfaceHover ${selected === node.id ? 'bg-ui-surfaceHover font-semibold' : ''}`}>{node.label}</button>)}</div></div>
      </div><aside className="min-w-0 self-start rounded-xl border border-ui-border bg-ui-surface p-5" aria-live="polite"><h2 className="break-words text-xl font-semibold">{focus?.label || 'Select an entity'}</h2><p className="mt-2 text-sm text-ui-text-secondary">Relationships with source evidence</p>{edges.map((edge,index) => <article key={`${edge.chunk_id}-${index}`} className="mt-5 border-t border-ui-border pt-4"><h3 className="break-words text-sm font-semibold leading-6">{label(edge.source)} <span className="font-normal text-ui-text-secondary">{edge.relationship.replaceAll('_',' ').toLowerCase()}</span> {label(edge.target)}</h3><blockquote className="mt-3 whitespace-pre-wrap break-words text-sm leading-7">{edge.quote}</blockquote><p className="mt-3 flex items-center gap-2 text-xs text-ui-text-secondary"><FileText size={14}/>Document version {edge.version}</p><details className="mt-3 text-xs text-ui-text-secondary"><summary>Source identifiers</summary><p className="mt-2 break-all">Document: {edge.document_id}</p><p className="mt-2 break-all">Passage: {edge.chunk_id}</p></details></article>)}</aside></div>
      <p className="text-xs leading-6 text-ui-text-secondary">A connection reflects an explicit relationship in the source text. It is not an inferred causal explanation or independently verified fact.</p>
    </>}
  </section>;
}
