"use client";

import { useCallback, useEffect, useState } from "react";
import { ArrowUpRight, FileText } from "lucide-react";
import { UploadDropzone } from "./upload-dropzone";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";
type Document = { id: string; filename: string; page_count: number; chunk_count: number; status: string };

export function DocumentRoom() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const load = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/documents`, { cache: "no-store", headers: getAuthHeaders() });
      if (response.ok) setDocuments((await response.json()).documents ?? []);
    } catch { /* API may still be starting. */ }
  }, []);
  // Load the external document collection after the browser mounts.
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { void load(); }, [load]);

  return <section className="document-grid" id="documents">{documents.map((doc, index) => <article className="document-card" key={doc.id}><div className={`file-icon ${["blue", "violet", "amber"][index % 3]}`}><FileText size={22} /></div><h3>{doc.filename}</h3><p>{doc.page_count} pages · {doc.chunk_count} chunks</p><div className="card-footer"><span className={`ready-dot ${doc.status !== "indexed" ? "pending-dot" : ""}`} /> {doc.status === "indexed" ? "Indexed" : "Ready"} <span className="open-link">Open <ArrowUpRight size={13} /></span></div></article>)}<UploadDropzone onUploaded={() => void load()} /></section>;
}
