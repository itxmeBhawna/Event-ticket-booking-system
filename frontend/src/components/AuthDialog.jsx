import { useState } from "react";
import { X } from "lucide-react";

export default function AuthDialog({ open, onClose, onSignIn, onSignUp }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ identifier: "", email: "", username: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (!open) return null;

  async function submit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") await onSignUp(form);
      else await onSignIn(form.identifier, form.password);
      onClose();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-ink/55 p-4 backdrop-blur-sm" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <section aria-labelledby="auth-title" aria-modal="true" className="relative w-full max-w-md rounded-3xl bg-paper p-7 shadow-2xl" role="dialog">
        <button className="absolute right-5 top-5 rounded-full p-2 text-ink/55 hover:bg-ink/5" aria-label="Close dialog" onClick={onClose}><X size={18} /></button>
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-coral">{mode === "login" ? "Welcome back" : "Join the guest list"}</p>
        <h2 className="mt-2 font-display text-4xl" id="auth-title">{mode === "login" ? "Sign in." : "Make it a night."}</h2>
        <p className="mt-2 text-sm text-ink/55">Your next unforgettable moment is one click away.</p>
        <form className="mt-7 space-y-4" onSubmit={submit}>
          {mode === "register" ? (
            <>
              <label className="form-label">Email<input className="form-input" type="email" required autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></label>
              <label className="form-label">Username<input className="form-input" minLength="3" maxLength="100" required autoComplete="username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} /></label>
            </>
          ) : (
            <label className="form-label">Email or username<input className="form-input" required autoComplete="username" value={form.identifier} onChange={(e) => setForm({ ...form, identifier: e.target.value })} /></label>
          )}
          <label className="form-label">Password<input className="form-input" type="password" minLength="8" maxLength="128" required autoComplete={mode === "login" ? "current-password" : "new-password"} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} /></label>
          {error && <p className="rounded-xl bg-rose-100 px-4 py-3 text-sm text-rose-800" role="alert">{error}</p>}
          <button className="button-primary w-full justify-center py-3" disabled={busy}>{busy ? "One moment..." : mode === "login" ? "Sign in" : "Create account"}</button>
        </form>
        <p className="mt-5 text-center text-sm text-ink/60">
          {mode === "login" ? "New here?" : "Already have an account?"}{" "}
          <button className="font-semibold text-moss underline underline-offset-4" onClick={() => { setError(""); setMode(mode === "login" ? "register" : "login"); }}>
            {mode === "login" ? "Create an account" : "Sign in"}
          </button>
        </p>
      </section>
    </div>
  );
}
