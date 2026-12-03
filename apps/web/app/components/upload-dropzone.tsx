"use client";

import { ChangeEvent, useRef, useState } from "react";
import { CheckCircle2, FileUp, Loader2, Plus, TriangleAlert } from "lucide-react";
import { getAuthHeaders } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function UploadDropzone({ onUploaded }: { onUploaded?: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [state, setState] = useState<"idle" | "uploading" | "success" | "error">("idle");
  const [message, setMessage] = useState("PDF up to 50 MB");

  async function upload(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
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
    event.target.value = "";
  }

  return (
    <button className={`upload-card upload-${state}`} onClick={() => inputRef.current?.click()} type="button">
      <input ref={inputRef} type="file" accept="application/pdf" onChange={upload} hidden />
      {state === "uploading" ? <Loader2 className="spin" size={25} /> : state === "success" ? <CheckCircle2 size={25} /> : state === "error" ? <TriangleAlert size={25} /> : <><Plus size={25} /><FileUp size={0} /></>}
      <strong>{state === "uploading" ? "Processing PDF" : state === "success" ? "Document ready" : state === "error" ? "Upload failed — try again" : "Add a document"}</strong>
      <span>{message}</span>
    </button>
  );
}
