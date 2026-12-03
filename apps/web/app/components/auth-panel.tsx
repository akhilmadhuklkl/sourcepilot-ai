"use client";

import { FormEvent, useEffect, useState } from "react";
import { LogIn, LogOut, UserPlus } from "lucide-react";
import { AUTH_TOKEN_KEY } from "../lib/auth-client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function AuthPanel() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [registering, setRegistering] = useState(false);
  const [message, setMessage] = useState("");

  // Browser storage is an external client-side source of truth.
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => setToken(localStorage.getItem(AUTH_TOKEN_KEY)), []);
  async function submit(event: FormEvent) {
    event.preventDefault();
    setMessage("Connecting…");
    const response = await fetch(`${API_URL}/auth/${registering ? "register" : "login"}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
    const data = await response.json();
    if (!response.ok) { setMessage(data.detail ?? "Authentication failed"); return; }
    localStorage.setItem(AUTH_TOKEN_KEY, data.access_token);
    setToken(data.access_token);
    window.dispatchEvent(new Event("sourcepilot-auth"));
    setMessage("Signed in");
  }
  function logout() { localStorage.removeItem(AUTH_TOKEN_KEY); setToken(null); window.dispatchEvent(new Event("sourcepilot-auth")); }

  if (token) return <button className="account-button" onClick={logout} type="button"><LogOut size={14} /> Sign out</button>;
  return <form className="auth-panel" onSubmit={submit}><input type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Email" required /><input type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Password" minLength={8} required /><button type="submit">{registering ? <UserPlus size={14} /> : <LogIn size={14} />} {registering ? "Create account" : "Sign in"}</button><button className="auth-switch" onClick={() => setRegistering(!registering)} type="button">{registering ? "Already have an account?" : "Create account"}</button>{message && <span>{message}</span>}</form>;
}
