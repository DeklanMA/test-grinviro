'use client'
import { login, setToken, getRole } from "@/lib/api";
import { useRouter } from "next/navigation";
import { useState } from "react";

export default function LoginPage() {
  const r = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      const res = await login(email, password);
      setToken(res.access_token, res.user.role);
      r.push("/dashboard");
    } catch (e) {
      setErr(e.message || "Login gagal");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="grid min-h-dvh place-items-center bg-gradient-to-br from-slate-50 to-slate-100 text-black">
      <div className="w-full max-w-md rounded-3xl border bg-white p-8 shadow-xl">
        <h1 className="mb-6 text-center text-2xl font-bold tracking-tight">Grinviro PBJ</h1>
        <p className="mb-6 text-center text-sm text-black">Silakan masuk untuk melanjutkan</p>

        {err ? <div className="mb-4 rounded-xl bg-rose-50 px-3 py-2 text-sm text-rose-700">{err}</div> : null}

        <form onSubmit={onSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium">Email</label>
            <input
              type="email"
              value={email}
              className="w-full rounded-xl border px-3 py-2 outline-none focus:ring-2 focus:ring-sky-300"
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Password</label>
            <input
              type="password"
              value={password}
              className="w-full rounded-xl border px-3 py-2 outline-none focus:ring-2 focus:ring-sky-300"
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>

          <button
            disabled={loading}
            className="w-full rounded-xl bg-sky-600 px-4 py-2 font-semibold text-white hover:bg-sky-700 disabled:opacity-60"
          >
            {loading ? "Memproses..." : "Masuk"}
          </button>
        </form>

        <div className="mt-6 text-center text-xs text-gray-500">
          Role Anda: <b>{getRole() || "-"}</b>
        </div>
      </div>
    </main>
  );
}
