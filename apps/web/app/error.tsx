"use client";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return <main className="error-screen"><div className="error-card"><span className="eyebrow">WORKSPACE ERROR</span><h1>Something interrupted your workspace.</h1><p>{error.message || "Please try again."}</p><button className="ghost-button" onClick={() => reset()} type="button">Try again</button></div></main>;
}
