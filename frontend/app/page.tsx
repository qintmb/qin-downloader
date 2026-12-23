"use client";

import { useState } from "react";
import { PlatformIcon } from "../components/platform-icons";

type Media = { id: string; type: "image" | "video"; thumbnail?: string; width?: number; height?: number; duration?: number; extension: string; formats: { format_id: string; resolution: string; filesize?: number }[] };
type Result = { job_id: string; capability?: string; platform: string; title?: string; author?: string; media_count: number; media: Media[]; expires_at: string };
const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const platforms = ["Instagram", "Threads", "X", "Facebook", "Reddit", "Discord", "TikTok"];

function readableSize(bytes?: number) { return bytes ? `${(bytes / 1024 / 1024).toFixed(1)} MB` : "Unknown size"; }

export default function Home() {
  const [url, setUrl] = useState(""); const [result, setResult] = useState<Result | null>(null); const [selected, setSelected] = useState<string[]>([]); const [busy, setBusy] = useState(false); const [message, setMessage] = useState("");
  async function analyze() {
    setBusy(true); setMessage(""); setResult(null);
    try { const response = await fetch(`${API}/api/v1/analyze`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url }) }); const data = await response.json(); if (!response.ok) throw new Error(data.detail?.error?.message ?? "Analysis failed."); setResult(data); setSelected(data.media.map((item: Media) => item.id)); }
    catch (error) { setMessage(error instanceof Error ? error.message : "Analysis failed."); } finally { setBusy(false); }
  }
  async function download(mode: "individual" | "zip") {
    if (!result || !selected.length) return; setBusy(true); setMessage("");
    try { const response = await fetch(`${API}/api/v1/download`, { method: "POST", headers: { "Content-Type": "application/json", "X-Job-Capability": result.capability ?? "" }, body: JSON.stringify({ job_id: result.job_id, selections: selected.map(media_id => ({ media_id, format_id: "best" })), download_mode: mode }) }); if (!response.ok) throw new Error("Download failed."); const blob = await response.blob(); const link = document.createElement("a"); link.href = URL.createObjectURL(blob); link.download = mode === "zip" ? `${result.platform}-media.zip` : `${result.platform}-media`; link.click(); URL.revokeObjectURL(link.href); }
    catch (error) { setMessage(error instanceof Error ? error.message : "Download failed."); } finally { setBusy(false); }
  }
  const toggle = (id: string) => setSelected(current => current.includes(id) ? current.filter(item => item !== id) : [...current, id]);
  return <main>
    <header className="topbar"><div className="brand-mark">Q</div><span className="brand-name">qin downloader</span><span className="beta">Beta</span></header>
    <section className="intro"><p className="kicker">PUBLIC MEDIA DOWNLOADER</p><h1>Every clip, in hand.</h1><p className="subtitle">Save public videos and images from your favorite platforms.</p><p className="availability">No account required. No permanent storage.</p></section>
    <section className="download-card"><div className="url-row"><input aria-label="Media URL" value={url} onChange={event => setUrl(event.target.value)} onKeyDown={event => event.key === "Enter" && analyze()} placeholder="Paste a media URL" /><button className="paste" onClick={() => navigator.clipboard.readText().then(setUrl)}>Paste</button></div><button className="analyze" disabled={busy || !url} onClick={analyze}>{busy ? "Analyzing…" : "Analyze media"}<span>↗</span></button>{message && <p className="error" role="alert">{message}</p>}</section>
    <section className="platforms" aria-label="Supported platforms"><p>Supported platforms</p><div className="platform-list">{platforms.map(platform => <span className="platform" title={platform} aria-label={platform} key={platform}><PlatformIcon name={platform} /></span>)}</div></section>
    {result && <section className="results"><div className="result-head"><div><p className="kicker">ANALYSIS RESULT · {result.platform}</p><h2>{result.title || "Media ready to download"}</h2>{result.author && <p className="muted">by {result.author}</p>}</div><div className="result-actions"><button className="ghost" onClick={() => setSelected(result.media.map(item => item.id))}>Select all</button><button className="dark" disabled={busy || !selected.length} onClick={() => download("zip")}>Download ZIP ({selected.length})</button></div></div><div className="media-grid">{result.media.map((item, index) => <article className={selected.includes(item.id) ? "media-card selected" : "media-card"} key={item.id} onClick={() => toggle(item.id)}><div className="thumb">{item.thumbnail ? <img src={item.thumbnail} alt={`Media ${index + 1}`} /> : <div className="thumb-placeholder">{item.type === "video" ? "▶" : "▧"}</div>}<span className="type-pill">{item.type}</span><span className="index">{String(index + 1).padStart(2, "0")}</span></div><div className="media-meta"><span>{item.width && item.height ? `${item.width} × ${item.height}` : item.extension.toUpperCase()}</span><span>{readableSize(item.formats[0]?.filesize)}</span></div></article>)}</div></section>}
    <footer><span>qin downloader</span><span>Respect creator rights</span></footer>
  </main>;
}
