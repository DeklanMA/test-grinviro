  "use client";

  import { useEffect, useState } from "react";
  import { getPbjOptions } from "@/lib/api";

  export default function PbjPicker({ value, onChange }) {
    const [opts, setOpts] = useState([]);
    const [loading, setLoading] = useState(false);

    async function load() {
      setLoading(true);
      try {
        const res = await getPbjOptions(); // tanpa query
        setOpts(res.options || []);
      } catch (e) {
        console.error("getPbjOptions error:", e);
        setOpts([]);
      } finally {
        setLoading(false);
      }
    }

    useEffect(() => {
      load();
    }, []);

    return (
      <div className="w-full max-w-md">
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Filter PBJ
        </label>
        <div className="flex items-center gap-2">
          <select
            value={value != null ? String(value) : ""}       // value -> string
            onChange={(e) => {
              const v = e.target.value;
              onChange?.(v ? Number(v) : null);             // kirim number/null ke parent
            }}
            className="min-w-[260px] rounded-xl border border-gray-300 px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-emerald-500"
          >
            <option value="">Semua PBJ</option>
            {opts.map((o) => (
              <option key={o.pbj_id} value={String(o.pbj_id)}>
                {o.label} — {o.subtitle}
              </option>
            ))}
          </select>
          {loading && <span className="text-xs text-gray-500">memuat…</span>}
        </div>

        {!loading && (
          <div className="mt-1 text-xs text-gray-500">
            {opts.length ? `${opts.length} opsi ditemukan` : "Tidak ada opsi"}
          </div>
        )}
      </div>
    );
  }
