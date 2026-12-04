"use client";

import { useCallback, useEffect, useState } from "react";
import { ArrowUpRight, FileText, Trash2 } from "lucide-react";
import { UploadDropzone } from "./upload-dropzone";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";
type Document = { id: string; filename: string; page_count: number; chunk_count: number; status: string };

export function DocumentRoom() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [message, setMessage] = useState("");
  const [selected, setSelected] = useState<Document | null>(null);
  const [loading, setLoading] = useState(true);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const load = useCallback(async () => {
    setLoading(true);
    setMessage("");
    try {
      const response = await fetch(`${API_URL}/documents`, { cache: "no-store", headers: getAuthHeaders() });
      if (!response.ok) throw new Error("document list unavailable");
      setDocuments((await response.json()).documents ?? []);
    } catch { setMessage("Backend unavailable. Start the API to load documents."); }
    finally { setLoading(false); }
  }, []);
  // Load the external document collection after the browser mounts.
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { void load(); }, [load]);

  async function remove(documentId: string) {
    if (!window.confirm("Delete this document and its indexed evidence?")) return;
    setDeletingId(documentId);
    try {
      const response = await fetch(`${API_URL}/documents/${documentId}`, { method: "DELETE", headers: getAuthHeaders() });
      if (response.ok) { setMessage("Document deleted."); if (selected?.id === documentId) setSelected(null); void load(); } else { setMessage("Could not delete this document."); }
    } catch { setMessage("Backend unavailable. Start the API and try again."); }
    finally { setDeletingId(null); }
  }

  const indexedCount = documents.filter((doc) => doc.status === "indexed").length;
  return <section className="document-grid" id="documents">{!loading && !message && <p className="document-summary" role="status"><strong>{indexedCount}</strong> indexed source{indexedCount === 1 ? "" : "s"} available for grounded answers</p>}{loading && <p className="document-message" role="status">Loading your document room…</p>}{!loading && !message && documents.length === 0 && <p className="document-message" role="status">No documents yet. Add a PDF to start asking grounded questions.</p>}{message && <p className="document-message" role="status">{message}</p>}{documents.map((doc, index) => <article className="document-card" key={doc.id}><div className={`file-icon ${["blue", "violet", "amber"][index % 3]}`}><FileText size={22} /></div><h3>{doc.filename}</h3><p>{doc.page_count} pages · {doc.chunk_count} chunks</p><div className="card-footer"><span className={`ready-dot ${doc.status !== "indexed" ? "pending-dot" : ""}`} /> {doc.status === "indexed" ? "Indexed" : "Ready"} <button className="open-link" type="button" onClick={() => setSelected(doc)}>Open <ArrowUpRight size={13} /></button><button className="delete-link" type="button" disabled={deletingId === doc.id} aria-label={deletingId === doc.id ? `Deleting ${doc.filename}` : `Delete ${doc.filename}`} onClick={() => void remove(doc.id)}><Trash2 size={13} /></button></div></article>)}<UploadDropzone onUploaded={() => void load()} />{selected && <div className="evidence-viewer document-viewer"><div className="viewer-head"><strong>{selected.filename}</strong><button onClick={() => setSelected(null)} type="button" aria-label="Close document preview"><span aria-hidden="true">×</span></button></div><iframe title={`Preview ${selected.filename}`} src={`${API_URL}/documents/${selected.id}/file`} /><div className="viewer-text"><span>DOCUMENT PREVIEW · {selected.page_count} PAGES</span><p>Review the original PDF source before asking a question.</p></div></div>}</section>;
}
