"use client";

import { useEffect, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function ServiceStatus() {
  const [online, setOnline] = useState<boolean | null>(null);
  useEffect(() => {
    let active = true;
    const check = () => fetch(`${API_URL}/health`, { cache: "no-store" }).then((response) => active && setOnline(response.ok)).catch(() => active && setOnline(false));
    void check();
    const timer = window.setInterval(check, 30_000);
    return () => { active = false; window.clearInterval(timer); };
  }, []);
  return <span className={`service-status ${online === false ? "service-offline" : ""}`} title={online === false ? "Backend unavailable" : "Backend reachable"}><span className="status-dot" /> {online === null ? "Checking services" : online ? "Services online" : "Backend offline"}</span>;
}
