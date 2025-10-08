"use client";

import { useRef, useState } from "react";
import { uploadBoq } from "@/lib/api";

export default function UploadBoqButton({ onSuccess }) {
  const inputRef = useRef(null);
  const [busy, setBusy] = useState(false);

  async function onPickFile(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      setBusy(true);
      const res = await uploadBoq(file);

      alert(`${res.message}\nPBJ #${res.pbj_id}\nItems: ${res.items_inserted}`);
      onSuccess?.(res); 
    } catch (err) {
      alert(err.message || "Gagal upload BOQ");
    } finally {
      setBusy(false);

      if (inputRef.current) inputRef.current.value = "";
    }
  }

  return (
    <>
      <input
        type="file"
        ref={inputRef}
        accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        className="hidden"
        onChange={onPickFile}
      />
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        disabled={busy}
        className="rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 shadow disabled:opacity-60"
        title="Import file BOQ (.xlsx) untuk membuat PBJ dan item"
      >
        {busy ? "Mengunggah…" : "Import BOQ (.xlsx)"}
      </button>
    </>
  );
}
