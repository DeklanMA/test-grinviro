// components/DashboardTable.jsx
"use client";

import ApproveActions from "./ApproveActions";
import StatusPill from "./StatusPill";

function ProgressRow({ progress }) {
  const Cell = ({ label, value }) => (
    <div className="flex items-center gap-2">
      <span className="w-20 shrink-0 text-xs text-gray-500">{label}</span>
      <StatusPill status={value} />
    </div>
  );
  return (
    <div className="flex flex-col gap-1">
      <Cell label="Supervisor" value={progress?.Supervisor ?? "-"} />
      <Cell label="Manager" value={progress?.Manager ?? "-"} />
      <Cell label="Finance" value={progress?.Finance ?? "-"} />
    </div>
  );
}

function History({ entries }) {
  if (!entries?.length) return <span className="text-xs text-gray-400">—</span>;
  return (
    <div className="max-h-40 space-y-1 overflow-auto pr-1">
      {entries.map((h, idx) => (
        <div key={idx} className="text-xs text-gray-700">
          <span className="font-medium">{h.role}</span>{" "}
          <span className="mx-1">→</span>
          <span className="font-semibold">{h.status}</span>
          {h.comment ? <span className="ml-1 text-gray-500">({h.comment})</span> : null}
          <div className="text-[11px] text-gray-500">{h.timestamp}</div>
        </div>
      ))}
    </div>
  );
}

const nf = new Intl.NumberFormat("id-ID");

export default function DashboardTable({ data, role, onRefresh }) {
  return (
    <div className="overflow-auto rounded-2xl border border-gray-200 shadow-sm">
      <table className="min-w-[1100px] w-full text-sm">
        <thead className="bg-gray-50">
          <tr className="text-left text-gray-600">
            <Th>PBJ</Th>
            <Th>Proyek</Th>
            <Th>Kode Item</Th>
            <Th>Deskripsi</Th>
            <Th>Qty</Th>
            <Th>Satuan</Th>
            <Th>Harga</Th>
            <Th>Total</Th>
            <Th>Vendor</Th>
            <Th>Lead</Th>
            <Th>Status</Th>
            <Th>Progress</Th>
            <Th>History (WIB)</Th>
            <Th className="text-right">Aksi</Th>
          </tr>
        </thead>
        <tbody className="divide-y">
          {data.map((row) => (
            <tr key={row.id} className="text-black hover:bg-gray-50/70">
              <Td>{row.nama_pbj}</Td>
              <Td>{row.nama_proyek}</Td>
              <Td>{row.kode_item}</Td>
              <Td className="max-w-[280px]">
                <div className="line-clamp-3">{row.deskripsi}</div>
              </Td>
              <Td>{row.qty ?? "-"}</Td>
              <Td>{row.satuan ?? "-"}</Td>
              <Td>{row.harga_satuan == null ? "-" : nf.format(row.harga_satuan)}</Td>
              <Td className="font-medium">{row.total == null ? "-" : nf.format(row.total)}</Td>
              <Td>{row.vendor ?? "-"}</Td>
              <Td>{row.lead_time ?? "-"}</Td>
              <Td>
                <StatusPill status={row.status} />
              </Td>
              <Td>
                <ProgressRow progress={row.approval_progress} />
              </Td>
              <Td>
                <History entries={row.approval_history} />
              </Td>
              <Td className="text-right">
                {["Supervisor", "Manager", "Finance"].includes(role) ? (
                  <ApproveActions item={row} role={role} onDone={onRefresh} />
                ) : (
                  <span className="text-xs text-gray-400">Tidak ada aksi</span>
                )}
              </Td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Th({ children, className = "" }) {
  return (
    <th className={`px-4 py-3 font-semibold ${className}`}>{children}</th>
  );
}
function Td({ children, className = "" }) {
  return <td className={`px-4 py-3 align-top ${className}`}>{children}</td>;
}
