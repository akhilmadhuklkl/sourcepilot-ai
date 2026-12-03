import { ArrowUpRight, FileText, FolderOpen, Plus, Search, ShieldCheck } from "lucide-react";

const documents = [
  { name: "Product Requirements.pdf", meta: "24 pages · Updated today", color: "blue" },
  { name: "Research Notes.pdf", meta: "18 pages · Updated yesterday", color: "violet" },
  { name: "Team Handbook.pdf", meta: "42 pages · Updated Nov 28", color: "amber" },
];

export default function Home() {
  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">S</span><span>SourcePilot</span></div>
        <nav className="nav">
          <a className="nav-item active" href="#workspace"><Search size={17} /> Research workspace</a>
          <a className="nav-item" href="#documents"><FolderOpen size={17} /> Document room</a>
          <a className="nav-item" href="#evaluation"><ShieldCheck size={17} /> Evaluation</a>
        </nav>
        <div className="sidebar-bottom"><div className="avatar">AM</div><div><strong>Workspace</strong><span>Personal research</span></div></div>
      </aside>

      <section className="content" id="workspace">
        <header className="topbar"><div><p className="eyebrow">RESEARCH WORKSPACE</p><h1>Good morning, Akhil</h1></div><button className="ghost-button"><Plus size={16} /> New collection</button></header>
        <section className="hero-card"><div><span className="pill">Evidence-first answers</span><h2>Ask your documents.<br /><em>Verify every answer.</em></h2><p>Upload your source material and explore grounded answers with page-level citations.</p></div><div className="hero-orbit"><span>PDF</span><span>⌁</span><span>AI</span></div></section>

        <div className="section-heading"><div><p className="eyebrow">YOUR SOURCES</p><h2>Document room</h2></div><button className="text-button">View all <ArrowUpRight size={15} /></button></div>
        <section className="document-grid" id="documents">{documents.map((doc) => <article className="document-card" key={doc.name}><div className={`file-icon ${doc.color}`}><FileText size={22} /></div><h3>{doc.name}</h3><p>{doc.meta}</p><div className="card-footer"><span className="ready-dot" /> Ready <span className="open-link">Open <ArrowUpRight size={13} /></span></div></article>)}<article className="upload-card"><Plus size={25} /><strong>Add a document</strong><span>PDF up to 50 MB</span></article></section>

        <section className="question-card"><div><p className="eyebrow">START EXPLORING</p><h2>What would you like to find?</h2><p>Ask a question across your indexed documents and inspect the evidence behind the answer.</p></div><div className="question-input"><span>Try “What are the key product risks?”</span><button><ArrowUpRight size={18} /></button></div></section>
      </section>
    </main>
  );
}
