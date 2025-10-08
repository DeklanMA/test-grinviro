"use client";

import { useState } from "react";
import ApproveModal from "./ApproveModal";
import { approveItem } from "@/lib/api";

export default function ApproveActions({ item, role, onDone }) {
  const [modal, setModal] = useState({ open: false, status: "Approved" });
  const [loading, setLoading] = useState(false);


  const canAct = (role, progress) => {
    if (role === "Supervisor") return progress.Supervisor === "-" ;
    if (role === "Manager") return progress.Supervisor === "Approved" && progress.Manager === "-";
    if (role === "Finance") return progress.Manager === "Approved" && progress.Finance === "-";
    return false;
  };

  const openModal = (status) => setModal({ open: true, status });
  const closeModal = () => setModal({ open: false, status: "Approved" });

  const submit = async ({ status, comment }) => {
    try {
      setLoading(true);
      await approveItem(item.id, { status, comment });
      onDone?.(); // refresh list
    } catch (e) {
      alert(e?.response?.data?.detail || "Gagal memproses item");
    } finally {
      setLoading(false);
      closeModal();
    }
  };

  return (
    <div className="flex items-center gap-2">
      <button
        disabled={loading}
        onClick={() => openModal("Approved")}
        className="rounded-xl bg-emerald-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
        title={`Approve sebagai ${role}`}
      >
        Approve
      </button>
      <button
        disabled={loading}
        onClick={() => openModal("Rejected")}
        className="rounded-xl bg-rose-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-rose-700 disabled:opacity-50"
        title={`Reject sebagai ${role}`}
      >
        Reject
      </button>

      <ApproveModal
        open={modal.open}
        onClose={closeModal}
        onSubmit={submit}
        defaultStatus={modal.status}
      />
    </div>
  );
}
