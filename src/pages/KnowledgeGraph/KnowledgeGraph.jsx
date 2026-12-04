import React, { useMemo, useState } from 'react';
import { Search, Network, List, ZoomIn, ZoomOut, RotateCcw, FileText, Info } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import WorkspaceGraph from './WorkspaceGraph';

// Synthetic demonstration only. The current graph API is not tenant-scoped.
const entities = [
  { id: 'payment', name: 'Payment Service', type: 'Service', x: 95, y: 160, summary: 'The service affected by the example incident.', sources: ['payment_incident.md'] },
  { id: 'incident', name: 'Incident 1001', type: 'Incident', x: 300, y: 100, summary: 'An illustrative incident connecting the payment and cache records.', sources: ['payment_incident.md', 'slack_thread.md'] },
  { id: 'redis', name: 'Redis Cluster', type: 'Infrastructure', x: 505, y: 180, summary: 'The infrastructure named in the example outage report.', sources: ['redis_outage.md'] },
  { id: 'discussion', name: 'Incident discussion', type: 'Conversation', x: 300, y: 265, summary: 'A sample team discussion about the incident.', sources: ['slack_thread.md'] },
];
const relations = [
  { from: 'payment', to: 'incident', label: 'affected by' },
  { from: 'incident', to: 'redis', label: 'mentions' },
  { from: 'incident', to: 'discussion', label: 'discussed in' },
];
const nodeById = Object.fromEntries(entities.map((node) => [node.id, node]));

export default function KnowledgeGraph() {
  const { account } = useSession();
  return account ? <WorkspaceGraph /> : <DemoGraph />;
}

function DemoGraph() {
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState('incident');
  const [mode, setMode] = useState('map');
  const [zoom, setZoom] = useState(1);
  const matches = useMemo(() => entities.filter((node) => `${node.name} ${node.type}`.toLowerCase().includes(query.toLowerCase().trim())), [query]);
  const focus = nodeById[selected];
  return <section className="space-y-6 text-ui-text-primary" aria-labelledby="graph-title">
    <header className="max-w-3xl"><p className="text-xs font-semibold tracking-wide text-ui-text-tertiary">Explore connections</p><h1 id="graph-title" className="mt-2 text-3xl font-semibold tracking-tight">Knowledge graph</h1><p className="mt-2 text-sm leading-6 text-ui-text-secondary">Follow entities to the documents that mention them. This is a synthetic demonstration; live organization graph data is unavailable until access controls are verified.</p></header>
    <div className="flex flex-wrap items-center gap-2 rounded-lg border border-ui-warning-border bg-ui-warning-bg px-4 py-3 text-sm text-ui-warning-text" role="status"><Info size={17} aria-hidden="true"/><span>Example relationships only. No live graph or document permissions are connected.</span></div>
    <div className="flex flex-wrap items-center justify-between gap-3"><label className="flex min-h-11 w-full max-w-md items-center gap-2 rounded-lg border border-ui-border bg-ui-surface px-3 focus-within:ring-2 focus-within:ring-brand-500"><Search size={17} aria-hidden="true"/><span className="sr-only">Find an entity</span><input className="w-full bg-transparent py-2 text-sm outline-none placeholder:text-ui-text-tertiary" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Find an entity or type"/></label><div className="inline-flex rounded-lg border border-ui-border bg-ui-surface p-1" aria-label="Graph view"><button type="button" aria-pressed={mode === 'map'} onClick={() => setMode('map')} className={`flex min-h-9 items-center gap-2 rounded px-3 text-sm ${mode === 'map' ? 'bg-ui-surfaceHover font-semibold' : 'text-ui-text-secondary'}`}><Network size={16}/>Map</button><button type="button" aria-pressed={mode === 'list'} onClick={() => setMode('list')} className={`flex min-h-9 items-center gap-2 rounded px-3 text-sm ${mode === 'list' ? 'bg-ui-surfaceHover font-semibold' : 'text-ui-text-secondary'}`}><List size={16}/>List</button></div></div>
    <div className="grid min-w-0 gap-5 lg:grid-cols-[minmax(0,1fr)_300px]"><div className="min-w-0 overflow-hidden rounded-xl border border-ui-border bg-ui-surface">
      {mode === 'map' ? <div className="relative min-h-[380px] overflow-auto bg-ui-bg p-5"><div className="mb-2 flex justify-end gap-1"><button aria-label="Zoom in" onClick={() => setZoom((value) => Math.min(1.5, value + .1))} className="rounded border border-ui-border bg-ui-surface p-2"><ZoomIn size={17}/></button><button aria-label="Zoom out" onClick={() => setZoom((value) => Math.max(.7, value - .1))} className="rounded border border-ui-border bg-ui-surface p-2"><ZoomOut size={17}/></button><button aria-label="Reset zoom" onClick={() => setZoom(1)} className="rounded border border-ui-border bg-ui-surface p-2"><RotateCcw size={17}/></button></div><svg viewBox="0 0 600 340" className="mx-auto min-w-[540px] max-w-[760px]" aria-hidden="true" style={{transform: `scale(${zoom})`, transformOrigin: 'center top'}}>{relations.map((edge) => <g key={`${edge.from}-${edge.to}`}><line x1={nodeById[edge.from].x} y1={nodeById[edge.from].y} x2={nodeById[edge.to].x} y2={nodeById[edge.to].y} stroke="rgb(var(--ui-border-hover))" strokeWidth="2"/><text x={(nodeById[edge.from].x + nodeById[edge.to].x)/2} y={(nodeById[edge.from].y + nodeById[edge.to].y)/2 - 7} textAnchor="middle" fontSize="11" fill="rgb(var(--ui-text-secondary))">{edge.label}</text></g>)}{entities.map((node) => <g key={node.id}><circle cx={node.x} cy={node.y} r="32" fill={selected === node.id ? 'rgb(var(--brand-500))' : 'rgb(var(--ui-surface))'} stroke="rgb(var(--brand-500))" strokeWidth="2"/><text x={node.x} y={node.y + 50} textAnchor="middle" fontSize="12" fill="rgb(var(--ui-text-primary))">{node.name}</text></g>)}</svg><p className="mt-2 text-xs text-ui-text-tertiary">Choose an entity from the accessible list below to inspect it.</p></div> : null}
      <div className="border-t border-ui-divider p-3"><h2 className="px-2 py-2 text-xs font-semibold uppercase tracking-wide text-ui-text-tertiary">Entities</h2>{matches.length ? <div className="grid gap-1 sm:grid-cols-2">{matches.map((node) => <button key={node.id} type="button" onClick={() => setSelected(node.id)} aria-pressed={selected === node.id} className={`flex min-h-11 items-center justify-between rounded-md px-3 py-2 text-left text-sm hover:bg-ui-surfaceHover focus-visible:outline-2 focus-visible:outline-brand-500 ${selected === node.id ? 'bg-ui-surfaceHover font-semibold' : ''}`}><span>{node.name}</span><span className="text-xs text-ui-text-secondary">{node.type}</span></button>)}</div> : <p className="p-3 text-sm text-ui-text-secondary">No example entities match. Try “Redis” or clear the search.</p>}</div>
    </div><aside className="self-start rounded-xl border border-ui-border bg-ui-surface p-5" aria-live="polite"><p className="text-xs font-medium uppercase tracking-wide text-ui-text-tertiary">Selected entity · synthetic</p><h2 className="mt-3 text-xl font-semibold">{focus.name}</h2><p className="mt-1 text-xs text-ui-text-tertiary">{focus.type}</p><p className="mt-4 text-sm leading-6 text-ui-text-secondary">{focus.summary}</p><div className="mt-6 border-t border-ui-divider pt-4"><h3 className="mb-2 text-sm font-semibold">Example source names</h3>{focus.sources.map((source) => <div key={source} className="flex items-center gap-2 py-2 text-sm text-ui-text-secondary"><FileText size={16} aria-hidden="true"/>{source}</div>)}<p className="mt-2 text-xs text-ui-text-tertiary">These are illustrative labels, not retrieved or permission-checked documents.</p></div></aside></div>
  </section>;
}

