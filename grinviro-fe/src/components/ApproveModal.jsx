"use client";

import { useState } from "react";

export default function ApproveModal({ open, onClose, onSubmit, defaultStatus }) {
  const [comment, setComment] = useState("");

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-black/30">
      <div className="w-full max-w-md rounded-2xl bg-white p-5 shadow-xl">
        <h3 className="mb-3 text-lg font-semibold">
          {defaultStatus === "Approved" ? "Konfirmasi Approve" : "Konfirmasi Reject"}
        </h3>

        <label className="mb-1 block text-sm text-gray-600">Komentar (opsional)</label>
        <textarea
          className="h-28 w-full resize-none rounded-xl border px-3 py-2 text-sm outline-none focus:border-gray-400"
          placeholder="Tulis komentar singkat…"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />

        <div className="mt-4 flex items-center justify-end gap-2">
          <button
            onClick={onClose}
            className="rounded-xl border px-3 py-2 text-sm hover:bg-gray-50"
          >
            Batal
          </button>
          <button
            onClick={() => onSubmit({ status: defaultStatus, comment })}
            className={`rounded-xl px-3 py-2 text-sm text-white ${
              defaultStatus === "Approved" ? "bg-emerald-600 hover:bg-emerald-700" : "bg-rose-600 hover:bg-rose-700"
            }`}
          >
            {defaultStatus === "Approved" ? "Approve" : "Reject"}
          </button>
        </div>
      </div>
    </div>
  );
}
