export default function StatusPill({ status }) {
  const s = (status || "-").toLowerCase();
  const map = {
    pending: "bg-gray-100 text-gray-700 border-gray-300",
    approved: "bg-emerald-100 text-emerald-700 border-emerald-300",
    rejected: "bg-rose-100 text-rose-700 border-rose-300",
    review: "bg-blue-100 text-blue-700 border-blue-300",
  };
  const cls = map[s] || "bg-gray-100 text-gray-700 border-gray-300";
  return (
    <span className={`inline-flex rounded-full border px-2 py-0.5 text-xs font-medium ${cls}`}>
      {status || "-"}
    </span>
  );
}
