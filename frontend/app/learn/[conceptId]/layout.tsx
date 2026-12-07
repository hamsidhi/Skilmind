import { Suspense } from "react";

// The concept page reads the URL param on the client; Suspense lets it render at request time.
export default function ConceptLayout({ children }: LayoutProps<"/learn/[conceptId]">) {
  return <Suspense fallback={<p className="text-muted">Loading…</p>}>{children}</Suspense>;
}
