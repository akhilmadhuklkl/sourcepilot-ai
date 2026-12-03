"use client";

import { FormEvent, useState } from "react";
import { ArrowUpRight, Loader2 } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function QuestionSearch() {
  const [question, setQuestion] = useState("");
  const [status, setStatus] = useState("Ask a question across your indexed documents.");
  const [results, setResults] = useState<Array<{ filename?: string; page_number?: number; text?: string; score?: number }>>([]);
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);

  async function search(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setStatus("Finding the strongest evidence…");
    try {
      const response = await fetch(`${API_URL}/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, limit: 3 }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Search failed");
      setAnswer(data.answer ?? "");
      setResults(data.evidence ?? []);
      setStatus(data.results?.length ? "Evidence found in your indexed documents." : "No supporting evidence found.");
    } catch (error) {
      setResults([]);
      setStatus(error instanceof Error ? error.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  return <div className="search-area"><form className="question-input" onSubmit={search}><input value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Try “What are the key product risks?”" aria-label="Ask your documents" /><button aria-label="Search" type="submit">{loading ? <Loader2 className="spin" size={18} /> : <ArrowUpRight size={18} />}</button></form><p className="search-status">{status}</p>{answer && <div className="answer-result"><span>GROUNDED ANSWER</span><p>{answer}</p></div>}{results.length > 0 && <div className="search-results">{results.map((result, index) => <article className="evidence-result" key={`${result.filename}-${result.page_number}-${index}`}><div><strong>{result.filename ?? "Document"}</strong><span>Page {result.page_number ?? "—"} · Score {((result.score ?? 0) * 100).toFixed(0)}%</span></div><p>{result.text}</p></article>)}</div>}</div>;
}
