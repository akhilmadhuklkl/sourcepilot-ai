import { ArrowUpRight, FolderOpen, Plus, Search, ShieldCheck } from "lucide-react";
import { DocumentRoom } from "./components/document-room";
import { QuestionSearch } from "./components/question-search";
import { AuthPanel } from "./components/auth-panel";
import { ConversationHistory } from "./components/conversation-history";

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
        <header className="topbar"><div><p className="eyebrow">RESEARCH WORKSPACE</p><h1>Good morning, Akhil</h1></div><div className="top-actions"><AuthPanel /><button className="ghost-button"><Plus size={16} /> New collection</button></div></header>
        <section className="hero-card"><div><span className="pill">Evidence-first answers</span><h2>Ask your documents.<br /><em>Verify every answer.</em></h2><p>Upload your source material and explore grounded answers with page-level citations.</p></div><div className="hero-orbit"><span>PDF</span><span>⌁</span><span>AI</span></div></section>

        <div className="section-heading"><div><p className="eyebrow">YOUR SOURCES</p><h2>Document room</h2></div><button className="text-button">View all <ArrowUpRight size={15} /></button></div>
        <DocumentRoom />

        <section className="question-card"><div><p className="eyebrow">START EXPLORING</p><h2>What would you like to find?</h2><p>Ask a question across your indexed documents and inspect the evidence behind the answer.</p></div><QuestionSearch /></section>
        <ConversationHistory />
        <section className="evaluation-card" id="evaluation"><div><p className="eyebrow">QUALITY CONTROL</p><h2>Evaluation cockpit</h2><p>Track whether retrieval finds the right evidence and whether answers stay grounded.</p></div><div className="metric-row"><div><strong>—</strong><span>Hit rate@3</span></div><div><strong>—</strong><span>Answer relevance</span></div><div><strong>—</strong><span>Citation coverage</span></div></div></section>
      </section>
    </main>
  );
}
