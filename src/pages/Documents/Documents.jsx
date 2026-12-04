import { useMemo, useState } from 'react';
import { ArrowDownUp, FileText, FolderOpen, Info, Search, ShieldAlert, X } from 'lucide-react';
import './Documents.css';
import { useSession } from '../../context/SessionContext';
import WorkspaceDocuments from './WorkspaceDocuments';

const samples = [
  { id: 'sample-incident-response', title: 'Incident response handbook', type: 'Guide', owner: 'Operations', updated: '2026-09-12', summary: 'Example of a team runbook that could be indexed for questions about incidents.' },
  { id: 'sample-service-catalog', title: 'Service ownership catalog', type: 'Reference', owner: 'Engineering', updated: '2026-08-24', summary: 'Example service inventory with ownership and dependency notes.' },
  { id: 'sample-access-review', title: 'Quarterly access review', type: 'Record', owner: 'Security', updated: '2026-07-18', summary: 'Example record of identity and access review procedures.' },
  { id: 'sample-release-process', title: 'Release process', type: 'Guide', owner: 'Engineering', updated: '2026-06-03', summary: 'Example release guidance and responsibilities.' },
];

export default function Documents() {
  const { account } = useSession();
  const [showSamples, setShowSamples] = useState(false);
  const [query, setQuery] = useState('');
  const [sort, setSort] = useState('title');
  const [selected, setSelected] = useState(null);
  const rows = useMemo(() => showSamples ? samples.filter((item) => `${item.title} ${item.type} ${item.owner}`.toLowerCase().includes(query.trim().toLowerCase())).sort((a, b) => sort === 'recent' ? b.updated.localeCompare(a.updated) : a.title.localeCompare(b.title)) : [], [showSamples, query, sort]);

  if (account) return <div className="documents-page"><header className="documents-header"><div><h1>Documents</h1><p>Upload, process, and search the sources in {account.workspace_name}.</p></div><span className="documents-mode">Signed-in workspace</span></header><WorkspaceDocuments /></div>;

  return <div className="documents-page">
    <header className="documents-header"><div><div className="documents-eyebrow">KNOWLEDGE / LIBRARY</div><h1>Documents</h1><p>Find and inspect the material behind your organization’s knowledge.</p></div><span className="documents-mode">{showSamples ? 'Sample library' : 'Live workspace'}</span></header>
    <div className="documents-status"><ShieldAlert size={18} aria-hidden="true" /><div><strong>Live document management is unavailable</strong><p>The current backend does not provide a safely scoped document catalog or reliable upload flow. No real documents are shown here. Use the sample library to explore the planned interaction.</p></div></div>
    <div className="documents-switch" role="group" aria-label="Library mode"><button type="button" className={!showSamples ? 'is-current' : ''} onClick={() => { setShowSamples(false); setSelected(null); }}>Live workspace</button><button type="button" className={showSamples ? 'is-current' : ''} onClick={() => { setShowSamples(true); setSelected(null); }}>Explore sample library</button></div>
    {!showSamples ? <div className="documents-empty"><FolderOpen size={32} strokeWidth={1.4} aria-hidden="true" /><h2>No accessible document catalog</h2><p>Document listing and upload will be enabled after backend access controls and ingestion are repaired. You can inspect a clearly labeled sample library in the meantime.</p><button type="button" onClick={() => setShowSamples(true)}>Explore sample library</button></div> : <div className="documents-layout"><section className="documents-list-section" aria-label="Sample documents"><div className="documents-toolbar"><div><h2>Sample documents</h2><p>Synthetic examples. No files are uploaded or indexed.</p></div><div className="documents-controls"><label className="documents-search"><Search size={16} aria-hidden="true" /><span className="sr-only">Search sample documents</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search examples" /></label><label className="documents-sort"><ArrowDownUp size={16} aria-hidden="true" /><span className="sr-only">Sort sample documents</span><select value={sort} onChange={(event) => setSort(event.target.value)}><option value="title">Title</option><option value="recent">Most recent</option></select></label></div></div><div className="documents-table-wrap"><table className="documents-table"><thead><tr><th>Document</th><th>Type</th><th>Owner</th><th>Example date</th></tr></thead><tbody>{rows.map((item) => <tr key={item.id} className={selected?.id === item.id ? 'is-selected' : ''}><td><button type="button" onClick={() => setSelected(item)}><FileText size={17} aria-hidden="true" />{item.title}</button></td><td>{item.type}</td><td>{item.owner}</td><td>{item.updated}</td></tr>)}</tbody></table>{rows.length === 0 && <p className="documents-no-results">No sample documents match “{query}”.</p>}</div><p className="documents-footnote"><Info size={15} /> Metadata above is illustrative and is not returned by the backend.</p></section>{selected && <aside className="documents-detail" aria-label="Sample document details"><div className="documents-detail-top"><span className="documents-eyebrow">SAMPLE DOCUMENT</span><button type="button" onClick={() => setSelected(null)} aria-label="Close document details"><X size={18} /></button></div><div className="documents-detail-icon"><FileText size={23} /></div><h2>{selected.title}</h2><p>{selected.summary}</p><dl><div><dt>Type</dt><dd>{selected.type}</dd></div><div><dt>Example owner</dt><dd>{selected.owner}</dd></div><div><dt>Example date</dt><dd>{selected.updated}</dd></div></dl><div className="documents-detail-note"><strong>Preview unavailable</strong><p>This is a synthetic catalog entry, not a stored document. No content, version history, or indexing status exists for it.</p></div></aside>}</div>}
  </div>;
}
