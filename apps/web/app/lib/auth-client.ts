export const AUTH_TOKEN_KEY = "sourcepilot_access_token";

export const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
export const SUPABASE_PUBLISHABLE_KEY = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;

export function supabaseEnabled() {
  return Boolean(SUPABASE_URL && SUPABASE_PUBLISHABLE_KEY);
}

export async function supabaseAuth(action: "signIn" | "signUp", email: string, password: string) {
  if (!supabaseEnabled()) return null;
  const response = await fetch(`${SUPABASE_URL}/auth/v1/${action === "signIn" ? "token?grant_type=password" : "signup"}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", apikey: SUPABASE_PUBLISHABLE_KEY! },
    body: JSON.stringify({ email, password }),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.msg ?? data.error_description ?? "Supabase authentication failed");
  return data;
}

export function getAuthHeaders(): HeadersInit {
  if (typeof window === "undefined") return {};
  const token = window.localStorage.getItem(AUTH_TOKEN_KEY);
  return token ? { Authorization: `Bearer ${token}` } : {};
}
