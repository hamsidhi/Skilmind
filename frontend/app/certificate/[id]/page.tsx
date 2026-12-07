"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { QRCodeSVG } from "qrcode.react";
import { api, type CertificateView } from "@/lib/api";

export default function CertificatePage() {
  const { id } = useParams<{ id: string }>();
  const [cert, setCert] = useState<CertificateView | null>(null);
  const [error, setError] = useState("");
  const [url, setUrl] = useState("");

  useEffect(() => {
    setUrl(window.location.href); // eslint-disable-line react-hooks/set-state-in-effect -- read once from the browser
    api<CertificateView>(`/api/certificates/${id}`).then(setCert).catch((e) => setError(e.message));
  }, [id]);

  if (error) return <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>;
  if (!cert) return <p className="text-muted">Checking certificate…</p>;
  const c = cert.credential;
  const s = c.credentialSubject;

  function download() {
    const blob = new Blob([JSON.stringify(c, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `skillmind-certificate-${id}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div role="status" className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium ${cert.verified ? "bg-good-soft text-good" : "bg-bad-soft text-bad"}`}>
        <span aria-hidden className="text-lg">{cert.verified ? "✓" : "✗"}</span>
        {cert.verified ? "Verified." : "Not valid."} {cert.reason}
      </div>

      <article className="card relative overflow-hidden p-10 text-center">
        <div aria-hidden className="absolute inset-x-0 top-0 h-2 bg-accent" />
        <p className="eyebrow">SkillMind certifies that</p>
        <h1 className="mt-4 text-4xl font-semibold tracking-tight">{s.name}</h1>
        <p className="mt-4 text-muted">has earned</p>
        <h2 className="mt-1 text-2xl font-semibold text-accent">{s.achievement.name}</h2>
        <p className="mx-auto mt-4 max-w-xl text-sm leading-6 text-muted">{s.achievement.criteria.narrative}</p>
        <div className="mx-auto mt-8 grid max-w-xl gap-2 text-left text-sm">
          {s.skillTranscript.map((t) => (
            <div key={t.module} className="flex items-center gap-3">
              <span className="w-48 shrink-0 truncate">{t.module}</span>
              <div className="h-1.5 flex-1 rounded-full bg-stone-200"><div className="h-1.5 rounded-full bg-good" style={{ width: `${t.masteryPercent}%` }} /></div>
              <span className="w-10 text-right text-muted">{t.masteryPercent}%</span>
            </div>
          ))}
        </div>
        <div className="mt-8 flex flex-wrap items-end justify-between gap-6 border-t border-line pt-6 text-left text-xs text-muted">
          <div className="space-y-1">
            <p>Learning style: <span className="text-ink">{s.learningStyle}</span></p>
            <p>Issued: <span className="text-ink">{c.validFrom.slice(0, 10)}</span> by {c.issuer.name}</p>
            <p>Certificate ID: <span className="font-mono text-ink">{id}</span></p>
            <p>Signature: {c.proof.cryptosuite} (Open Badges 3.0 / W3C Verifiable Credential)</p>
          </div>
          {url && <QRCodeSVG value={url} size={96} aria-label="QR code linking to this verification page" />}
        </div>
      </article>

      <div className="flex flex-wrap gap-3">
        <button className="btn-ghost" onClick={() => navigator.clipboard?.writeText(url)}>Copy verification link</button>
        <button className="btn-ghost" onClick={download}>Download credential (JSON)</button>
        <button className="btn-ghost" onClick={() => window.print()}>Print</button>
      </div>
    </div>
  );
}
