import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AI-Powered Conversational Data Analyst",
  description: "Upload datasets, ask questions, and get analytics, charts, insights, and recommendations.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">{children}</body>
    </html>
  );
}
