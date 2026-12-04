"use client";

import { useEffect, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

type Metrics = { cases: number; hit: number; relevance: number; citations: number };

export function EvaluationCockpit() {
  const [metrics, setMetrics] = useState<Metrics>({ cases: 0, hit: 0, relevance: 0, citations: 0 });
  const [loadError, setLoadError] = useState(false);

  useEffect(() => {
    const recordAnswer = (event: Event) => {
      const data = (event as CustomEvent<Record<string, unknown>>).detail;
      setMetrics((current) => {
        const cases = current.cases + 1;
        const hasEvidence = Array.isArray(data.evidence) && data.evidence.length > 0;
        const isRelevant = data.grounded === true && data.answer && !String(data.answer).startsWith("I don't know");
        const hasCitation = Array.isArray(data.citations) && data.citations.length > 0;
        return { cases, hit: (current.hit * current.cases + Number(hasEvidence)) / cases, relevance: (current.relevance * current.cases + Number(isRelevant)) / cases, citations: (current.citations * current.cases + Number(hasCitation)) / cases };
      });
    };
    window.addEventListener("sourcepilot:answer", recordAnswer);
    fetch(`${API_URL}/conversations`, { headers: { Authorization: `Bearer ${localStorage.getItem("sourcepilot_token") ?? "demo-token"}` }, cache: "no-store" })
      .then((response) => response.ok ? response.json() : { conversations: [] })
      .then((data) => {
        const messages = (data.conversations ?? []).flatMap((conversation: { messages?: Array<Record<string, unknown>> }) => conversation.messages ?? []);
        if (!messages.length) return;
        const grounded = messages.filter((message: Record<string, unknown>) => Array.isArray(message.evidence) && (message.evidence as unknown[]).length > 0);
        const cited = grounded.filter((message: Record<string, unknown>) => Array.isArray(message.citations) && (message.citations as unknown[]).length > 0);
        const relevant = messages.filter((message: Record<string, unknown>) => message.grounded === true && message.answer && !String(message.answer).startsWith("I don't know"));
        setMetrics({ cases: messages.length, hit: grounded.length / messages.length, relevance: relevant.length / messages.length, citations: cited.length / messages.length });
      })
      .catch(() => setLoadError(true));
    return () => window.removeEventListener("sourcepilot:answer", recordAnswer);
  }, []);

  const percent = (value: number) => metrics.cases ? `${Math.round(value * 100)}%` : "—";
  return <div className="evaluation-summary"><div className="metric-row"><div><strong>{percent(metrics.hit)}</strong><span>Hit rate@3</span></div><div><strong>{percent(metrics.relevance)}</strong><span>Answer relevance</span></div><div><strong>{percent(metrics.citations)}</strong><span>Citation coverage</span></div></div><p className="evaluation-note" role="status">{loadError ? "Historical metrics unavailable while the backend is offline." : metrics.cases ? `Based on ${metrics.cases} answered question${metrics.cases === 1 ? "" : "s"}.` : "Answer questions to build your evaluation baseline."}</p></div>;
}
