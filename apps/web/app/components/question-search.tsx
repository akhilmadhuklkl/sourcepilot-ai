"use client";

import { FormEvent, useState } from "react";
import { ArrowUpRight, ExternalLink, Loader2, X } from "lucide-react";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function QuestionSearch() {
  const [question, setQuestion] = useState("");
  const [status, setStatus] = useState("Ask a question across your indexed documents.");
  const [results, setResults] = useState<Array<{ document_id?: string; filename?: string; page_number?: number; text?: string; score?: number }>>([]);
  const [answer, setAnswer] = useState("");
  const [selected, setSelected] = useState<typeof results[number] | null>(null);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [loading, setLoading] = useState(false);

  async function search(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setStatus("Finding the strongest evidence…");
    try {
      const response = await fetch(`${API_URL}/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...getAuthHeaders() },
        body: JSON.stringify({ question, limit: 3, conversation_id: conversationId }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Search failed");
      setAnswer(data.answer ?? "");
      setConversationId(data.conversation_id);
      setResults(data.evidence ?? []);
      window.dispatchEvent(new CustomEvent("sourcepilot:answer", { detail: data }));
      setStatus(data.evidence?.length ? "Evidence found in your indexed documents." : "No supporting evidence found.");
    } catch (error) {
      setResults([]);
      setStatus(error instanceof Error ? error.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  return <div className="search-area"><form className="question-input" onSubmit={search}><input value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Try “What are the key product risks?”" aria-label="Ask your documents" /><button aria-label="Search" type="submit">{loading ? <Loader2 className="spin" size={18} /> : <ArrowUpRight size={18} />}</button></form><p className="search-status">{status}</p>{answer && <div className="answer-result"><span>GROUNDED ANSWER</span><p>{answer}</p></div>}{results.length > 0 && <div className="search-results">{results.map((result, index) => <button className="evidence-result" key={`${result.filename}-${result.page_number}-${index}`} onClick={() => setSelected(result)} type="button"><div><strong>{result.filename ?? "Document"}</strong><span>Page {result.page_number ?? "—"} · Score {((result.score ?? 0) * 100).toFixed(0)}% <ExternalLink size={11} /></span></div><p>{result.text}</p></button>)}</div>}{selected?.document_id && <div className="evidence-viewer"><div className="viewer-head"><strong>{selected.filename}</strong><button onClick={() => setSelected(null)} type="button" aria-label="Close evidence viewer"><X size={16} /></button></div><iframe title="Source PDF" src={`${API_URL}/documents/${selected.document_id}/file#page=${selected.page_number ?? 1}`} /><div className="viewer-text"><span>EXTRACTED PAGE EVIDENCE · PAGE {selected.page_number}</span><p>{selected.text}</p></div></div>}</div>;
}
