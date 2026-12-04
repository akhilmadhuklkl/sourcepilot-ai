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
  const load = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/documents`, { cache: "no-store", headers: getAuthHeaders() });
      if (response.ok) setDocuments((await response.json()).documents ?? []);
    } catch { setMessage("Backend unavailable. Start the API to load documents."); }
  }, []);
  // Load the external document collection after the browser mounts.
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { void load(); }, [load]);

  async function remove(documentId: string) {
    if (!window.confirm("Delete this document and its indexed evidence?")) return;
    try {
      const response = await fetch(`${API_URL}/documents/${documentId}`, { method: "DELETE", headers: getAuthHeaders() });
      if (response.ok) { setMessage("Document deleted."); void load(); } else { setMessage("Could not delete this document."); }
    } catch { setMessage("Backend unavailable. Start the API and try again."); }
  }

  return <section className="document-grid" id="documents">{message && <p className="document-message" role="status">{message}</p>}{documents.map((doc, index) => <article className="document-card" key={doc.id}><div className={`file-icon ${["blue", "violet", "amber"][index % 3]}`}><FileText size={22} /></div><h3>{doc.filename}</h3><p>{doc.page_count} pages · {doc.chunk_count} chunks</p><div className="card-footer"><span className={`ready-dot ${doc.status !== "indexed" ? "pending-dot" : ""}`} /> {doc.status === "indexed" ? "Indexed" : "Ready"} <span className="open-link">Open <ArrowUpRight size={13} /></span><button className="delete-link" type="button" aria-label={`Delete ${doc.filename}`} onClick={() => void remove(doc.id)}><Trash2 size={13} /></button></div></article>)}<UploadDropzone onUploaded={() => void load()} /></section>;
}
