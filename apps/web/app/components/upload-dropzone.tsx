"use client";

import { ChangeEvent, DragEvent, useRef, useState } from "react";
import { CheckCircle2, FileUp, Loader2, Plus, TriangleAlert } from "lucide-react";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function UploadDropzone({ onUploaded }: { onUploaded?: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [state, setState] = useState<"idle" | "uploading" | "success" | "error">("idle");
  const [message, setMessage] = useState("PDF up to 50 MB");
  const [dragging, setDragging] = useState(false);

  async function uploadFile(file?: File) {
    if (!file) return;
    if (file.type !== "application/pdf") {
      setState("error");
      setMessage("Please choose a PDF file");
      return;
    }
    if (file.size > 50 * 1024 * 1024) {
      setState("error");
      setMessage("This PDF is larger than 50 MB");
      return;
    }

    setState("uploading");
    setMessage("Extracting page metadata…");
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/documents/upload`, { method: "POST", headers: getAuthHeaders(), body: formData });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail ?? "Upload failed");
      setState("success");
      setMessage(`${file.name} · ${result.page_count} pages indexed`);
      onUploaded?.();
    } catch (error) {
      setState("error");
      setMessage(error instanceof Error ? error.message : "Upload failed. Check that the API is running.");
    }
  }

  function upload(event: ChangeEvent<HTMLInputElement>) {
    void uploadFile(event.target.files?.[0]);
    event.target.value = "";
  }

  function handleDrop(event: DragEvent<HTMLButtonElement>) {
    event.preventDefault();
    setDragging(false);
    void uploadFile(event.dataTransfer.files?.[0]);
  }

  return (
    <button className={`upload-card upload-${state}${dragging ? " upload-dragging" : ""}`} onClick={() => inputRef.current?.click()} onDragEnter={(event) => { event.preventDefault(); setDragging(true); }} onDragOver={(event) => event.preventDefault()} onDragLeave={() => setDragging(false)} onDrop={handleDrop} type="button" aria-busy={state === "uploading"} aria-label={state === "uploading" ? "Processing PDF upload" : "Add a PDF document"}>
      <input ref={inputRef} type="file" accept="application/pdf" onChange={upload} hidden />
      {state === "uploading" ? <Loader2 className="spin" size={25} /> : state === "success" ? <CheckCircle2 size={25} /> : state === "error" ? <TriangleAlert size={25} /> : <><Plus size={25} /><FileUp size={0} /></>}
      <strong>{state === "uploading" ? "Processing PDF" : state === "success" ? "Document ready" : state === "error" ? "Upload failed — try again" : dragging ? "Drop PDF here" : "Add a document"}</strong>
      <span role="status" aria-live="polite">{message}</span>
    </button>
  );
}
