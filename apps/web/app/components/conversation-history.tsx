"use client";

import { useEffect, useState } from "react";
import { History } from "lucide-react";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";
type Conversation = { id: string; title: string; message_count: number };

export function ConversationHistory() {
  const [items, setItems] = useState<Conversation[]>([]);
  useEffect(() => { fetch(`${API_URL}/conversations`, { headers: getAuthHeaders() }).then((response) => response.ok ? response.json() : { conversations: [] }).then((data) => setItems(data.conversations ?? [])).catch(() => setItems([])); }, []);
  return <section className="history-card"><div className="history-title"><span><History size={15} /> Recent research</span><small>{items.length} sessions</small></div>{items.length === 0 ? <p className="history-empty">Your answered questions will appear here.</p> : <div className="history-list">{items.slice(0, 4).map((item) => <div className="history-item" key={item.id}><strong>{item.title}</strong><span>{item.message_count} message{item.message_count === 1 ? "" : "s"}</span></div>)}</div>}</section>;
}
