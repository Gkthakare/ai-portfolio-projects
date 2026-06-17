import { useMemo, useState } from "react";

/** Parse JSON from fetch; if body is HTML/plain error, surface first 200 chars. */
async function readJsonResponse(res) {
  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    throw new Error(`HTTP ${res.status}: ${text.replace(/\s+/g, " ").slice(0, 200)}`);
  }
  if (!res.ok) {
    const d = data?.detail;
    let msg = res.statusText;
    if (typeof d === "string") msg = d;
    else if (Array.isArray(d)) msg = d.map((x) => x.msg || JSON.stringify(x)).join("; ");
    else if (d != null) msg = String(d);
    throw new Error(msg);
  }
  return data;
}

const defaultUserId = () => {
  const k = "rag_user_id";
  let v = localStorage.getItem(k);
  if (!v) {
    v = crypto.randomUUID();
    localStorage.setItem(k, v);
  }
  return v;
};

export default function App() {
  const userId = useMemo(() => defaultUserId(), []);
  const [message, setMessage] = useState("");
  const [log, setLog] = useState([]);
  const [busy, setBusy] = useState(false);

  const push = (role, text) => setLog((l) => [...l, { role, text, t: Date.now() }]);

  async function onUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    const fd = new FormData();
    fd.append("file", file);
    try {
      const res = await fetch(`/users/${encodeURIComponent(userId)}/upload`, {
        method: "POST",
        body: fd,
      });
      const data = await readJsonResponse(res);
      push("system", `Uploaded ${file.name}: indexed ${data.chunks_indexed} chunks (doc ${data.document_id}).`);
    } catch (err) {
      push("system", `Upload failed: ${err.message}`);
    } finally {
      setBusy(false);
      e.target.value = "";
    }
  }

  async function onSend(e) {
    e.preventDefault();
    if (!message.trim() || busy) return;
    setBusy(true);
    const q = message.trim();
    setMessage("");
    push("user", q);
    try {
      const res = await fetch(`/users/${encodeURIComponent(userId)}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: q, top_k: 6 }),
      });
      const data = await readJsonResponse(res);
      push("assistant", `${data.answer}\n\n(used ${data.chunks_used} chunks)`);
    } catch (err) {
      push("system", `Chat failed: ${err.message}`);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page">
      <header className="header">
        <h1>Chat with your PDFs</h1>
        <p className="sub">
          User scope: <code>{userId}</code> (stored in this browser). Run the FastAPI backend on port{" "}
          <strong>8001</strong> for the Vite proxy.
        </p>
      </header>

      <section className="panel">
        <label className="upload">
          <input type="file" accept="application/pdf" disabled={busy} onChange={onUpload} />
          <span>Upload PDF</span>
        </label>
      </section>

      <section className="chat">
        <div className="messages">
          {log.map((m) => (
            <div key={m.t + m.role} className={`msg ${m.role}`}>
              <div className="role">{m.role}</div>
              <div className="text">{m.text}</div>
            </div>
          ))}
        </div>
        <form className="composer" onSubmit={onSend}>
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask something about your documents..."
            disabled={busy}
          />
          <button type="submit" disabled={busy}>
            {busy ? "…" : "Send"}
          </button>
        </form>
      </section>
    </div>
  );
}
