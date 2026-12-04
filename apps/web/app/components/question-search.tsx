"use client";

import { FormEvent, KeyboardEvent, useState } from "react";
import { ArrowUpRight, Check, Copy, ExternalLink, Loader2, X } from "lucide-react";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";
type Evidence = { document_id?: string; filename?: string; page_number?: number; text?: string; score?: number };
type Citation = { filename?: string; page_number?: number };

export function QuestionSearch() {
  const [question, setQuestion] = useState("");
  const [status, setStatus] = useState("Ask a question across your indexed documents.");
  const [results, setResults] = useState<Evidence[]>([]);
  const [citations, setCitations] = useState<Citation[]>([]);
  const [answer, setAnswer] = useState("");
  const [mode, setMode] = useState("");
  const [latencyMs, setLatencyMs] = useState<number | null>(null);
  const [selected, setSelected] = useState<Evidence | null>(null);
  const [conversationId, setConversationId] = useState<string>();
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  async function search(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setStatus("Finding the strongest evidence…");
    try {
      const response = await fetch(`${API_URL}/answer`, { method: "POST", headers: { "Content-Type": "application/json", ...getAuthHeaders() }, body: JSON.stringify({ question, limit: 3, conversation_id: conversationId }) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Search failed");
      setAnswer(data.answer ?? "");
      setCopied(false);
      setMode(data.mode ?? "");
      setLatencyMs(typeof data.latency_ms === "number" ? data.latency_ms : null);
      setCitations(data.citations ?? []);
      setConversationId(data.conversation_id);
      setResults(data.evidence ?? []);
      setStatus(data.evidence?.length ? "Evidence found in your indexed documents." : "No supporting evidence found.");
      window.dispatchEvent(new CustomEvent("sourcepilot:answer", { detail: data }));
    } catch (error) {
      setAnswer(""); setMode(""); setLatencyMs(null); setCitations([]); setResults([]);
      setStatus(error instanceof Error ? error.message : "Search failed");
    } finally { setLoading(false); }
  }

  async function copyAnswer() {
    if (!answer) return;
    const sourceText = citations.length > 0 ? `\n\nSources:\n${citations.map((citation, index) => `[${index + 1}] ${citation.filename ?? "Document"} · p. ${citation.page_number ?? "—"}`).join("\n")}` : "";
    try {
      await navigator.clipboard.writeText(`${answer}${sourceText}`);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setStatus("Copy failed. Select the answer text manually.");
    }
  }

  function clearAnswer() {
    setAnswer("");
    setMode("");
    setLatencyMs(null);
    setCitations([]);
    setResults([]);
    setSelected(null);
    setCopied(false);
    setStatus("Ask a question across your indexed documents.");
  }

  function handleQuestionKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  }

  return <div className="search-area"><form className="question-input" onSubmit={search} aria-busy={loading}><input value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={handleQuestionKeyDown} placeholder="Try “What are the key product risks?”" aria-label="Ask your documents" /><button aria-label={loading ? "Searching documents" : "Search documents"} type="submit" disabled={loading}>{loading ? <Loader2 className="spin" size={18} /> : <ArrowUpRight size={18} />}</button></form><p className="search-hint">Press Ctrl/Cmd + Enter to ask</p><p className="search-status" role="status" aria-live="polite">{status}</p>{answer && <div className="answer-result" aria-live="polite"><div className="answer-meta"><span>GROUNDED ANSWER {mode === "llm" ? "· GEMINI" : mode ? "· EXTRACTIVE FALLBACK" : ""}{latencyMs !== null ? ` · ${latencyMs} ms` : ""}</span><span className="answer-actions"><button className="copy-answer" type="button" onClick={() => void copyAnswer} aria-label="Copy answer with citations">{copied ? <Check size={13} /> : <Copy size={13} />} {copied ? "Copied" : "Copy"}</button><button className="copy-answer" type="button" onClick={clearAnswer} aria-label="Clear answer and evidence"><X size={13} /> Clear</button></span></div><p>{answer}</p>{citations.length > 0 && <div className="citation-list" aria-label="Answer citations">{citations.map((citation, index) => <span className="citation-chip" key={`${citation.filename}-${citation.page_number}-${index}`}>[{index + 1}] {citation.filename ?? "Document"} · p. {citation.page_number ?? "—"}</span>)}</div>}</div>}{results.length > 0 && <div className="search-results">{results.map((result, index) => <button className="evidence-result" key={`${result.filename}-${result.page_number}-${index}`} onClick={() => setSelected(result)} type="button"><div><strong>{result.filename ?? "Document"}</strong><span>Page {result.page_number ?? "—"} · Score {((result.score ?? 0) * 100).toFixed(0)}% <ExternalLink size={11} /></span></div><p>{result.text}</p></button>)}</div>}{selected?.document_id && <div className="evidence-viewer"><div className="viewer-head"><strong>{selected.filename}</strong><button onClick={() => setSelected(null)} type="button" aria-label="Close evidence viewer"><X size={16} /></button></div><iframe title="Source PDF" src={`${API_URL}/documents/${selected.document_id}/file#page=${selected.page_number ?? 1}`} /><div className="viewer-text"><span>EXTRACTED PAGE EVIDENCE · PAGE {selected.page_number}</span><p>{selected.text}</p></div></div>}</div>;
}
