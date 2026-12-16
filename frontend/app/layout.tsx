import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "GraphRAG vs Vector RAG",
  description: "The same questions answered by vector, graph and hybrid retrieval, measured side by side.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="topbar">
          <span className="brand">GraphRAG vs Vector RAG</span>
          <nav>
            <Link href="/">Compare</Link>
            <Link href="/graph">Graph</Link>
            <Link href="/eval">Evaluation</Link>
          </nav>
        </header>
        <main className="wide">{children}</main>
      </body>
    </html>
  );
}
