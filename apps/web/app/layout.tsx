import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SourcePilot AI",
  description: "Ask your documents. Verify every answer.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
