"use client";

import { useCallback, useEffect, useState } from "react";
import { History, RefreshCw } from "lucide-react";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";
type Conversation = { id: string; title: string; message_count: number };

export function ConversationHistory() {
  const [items, setItems] = useState<Conversation[]>([]);
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(true);
  const loadHistory = useCallback(() => {
    setLoading(true);
    setError(false);
    fetch(`${API_URL}/conversations`, { headers: getAuthHeaders() })
      .then((response) => { if (!response.ok) throw new Error("history unavailable"); return response.json(); })
      .then((data) => setItems(data.conversations ?? []))
      .catch(() => { setItems([]); setError(true); })
      .finally(() => setLoading(false));
  }, []);
  useEffect(() => {
    fetch(`${API_URL}/conversations`, { headers: getAuthHeaders() })
      .then((response) => { if (!response.ok) throw new Error("history unavailable"); return response.json(); })
      .then((data) => setItems(data.conversations ?? []))
      .catch(() => { setItems([]); setError(true); })
      .finally(() => setLoading(false));
  }, []);
  return <section className="history-card"><div className="history-title"><span><History size={15} /> Recent research</span><small>{items.length} sessions</small></div>{error ? <div className="history-empty"><p>History unavailable while the backend is offline.</p><button className="text-button" onClick={loadHistory} disabled={loading}><RefreshCw size={13} /> {loading ? "Retrying…" : "Retry"}</button></div> : items.length === 0 ? <p className="history-empty">Your answered questions will appear here.</p> : <div className="history-list">{items.slice(0, 4).map((item) => <div className="history-item" key={item.id}><strong>{item.title}</strong><span>{item.message_count} message{item.message_count === 1 ? "" : "s"}</span></div>)}</div>}</section>;
}
