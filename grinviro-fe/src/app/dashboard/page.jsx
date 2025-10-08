// src/app/dashboard/page.jsx
"use client";
import { useEffect, useState } from "react";
import { clearAuth, getDashboard, getRole, getToken } from "@/lib/api";
import DashboardTable from "@/components/DashboardTable";
import RoleBadge from "@/components/RoleBadge";
import { useRouter } from "next/navigation";
import DashboardToolbar from "@/components/DashboardToolbar";

export default function DashboardPage() {
  const r = useRouter();
  const [data, setData] = useState([]);
  const [meta, setMeta] = useState({ role: "-", filtered_by_pbj: "All", total_items: 0 });
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");
  const [pbjId, setPbjId] = useState(null);
  const [role, setRole] = useState("-");

  useEffect(() => {
    if (!getToken()) {
      r.replace("/login");
      return;
    }
    setRole(getRole() || "-");
    load(null);
   
  }, []);

  async function load(id) {
    setLoading(true);
    setErr("");
    try {
      const res = await getDashboard(id || undefined);
      setData(res.data || []);
      setMeta({ role: res.role, filtered_by_pbj: res.filtered_by_pbj, total_items: res.total_items });
    } catch (e) {
      setErr(e.message || "Gagal memuat data");
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    clearAuth();
    r.push("/login");
  }

  return (
    <main className="min-h-dvh bg-slate-50 text-black">
      <header className="sticky top-0 z-10 border-b bg-white/80 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-xl font-bold tracking-tight">Dashboard PBJ</h1>
            <p className="text-xs text-gray-500">Monitoring status & history approval (WIB)</p>
          </div>
          <div className="flex items-center gap-3">
            <RoleBadge role={role} />
            <button onClick={logout} className="rounded-xl border px-3 py-1.5 text-sm font-medium hover:bg-gray-50">
              Logout
            </button>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        <DashboardToolbar
          selectedPbj={pbjId}
          onSelectPbj={(id) => { setPbjId(id); load(id); }}  // reload saat ganti PBJ
          onReload={() => load(pbjId)}                      // reload setelah upload berhasil
          className="mb-4"
        />

        {loading ? (
          <div className="flex h-60 items-center justify-center text-gray-500">Memuat…</div>
        ) : err ? (
          <div className="rounded-2xl bg-rose-50 px-4 py-3 text-rose-700">{err}</div>
        ) : data.length === 0 ? (
          <div className="rounded-2xl bg-amber-50 px-4 py-3 text-amber-700">Tidak ada data.</div>
        ) : (
          <div className="flex flex-col gap-2">
            <DashboardTable data={data} role={role} onRefresh={() => load(pbjId)} />
          </div>
        )}
      </section>
    </main>
  );
}
