import { Suspense } from "react";

export default function CertificateLayout({ children }: LayoutProps<"/certificate/[id]">) {
  return <Suspense fallback={<p className="text-muted">Loading…</p>}>{children}</Suspense>;
}
