// src/components/DashboardToolbar.jsx
"use client";

import { useEffect, useState } from "react";
import PbjPicker from "./PbjPicker";
import UploadBoqButton from "./UploadBoqButton";
import { exportAllPbj, exportPbj, getRole } from "@/lib/api";

export default function DashboardToolbar({
  selectedPbj,
  onSelectPbj,
  onReload,         
  className,
}) {
  const [downloading, setDownloading] = useState(false);
  const [role, setRole] = useState(null);  
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    setRole(getRole() || "-");             
  }, []);

  async function handleExportAll() {
    try {
      setDownloading(true);
      await exportAllPbj(selectedPbj || undefined);
    } catch (e) {
      alert(e.message || "Gagal export");
    } finally {
      setDownloading(false);
    }
  }


  return (
    <div className={`flex flex-col md:flex-row items-center justify-between gap-4 ${className || ""}`}>
      <PbjPicker value={selectedPbj} onChange={onSelectPbj} />

      <div className="flex gap-2">

        {mounted && role === "Requester" && (
          <UploadBoqButton onSuccess={() => onReload?.()} />
        )}

        <button
          onClick={handleExportAll}
          disabled={downloading}
          className="rounded-xl bg-amber-600 hover:bg-amber-700 text-white px-4 py-2 shadow disabled:opacity-60"
          title="Export semua PBJ yang terlihat sesuai filter & role"
        >
          {downloading ? "Exporting…" : "Export Rekap (All/Filtered)"}
        </button>
      </div>
    </div>
  );
}
