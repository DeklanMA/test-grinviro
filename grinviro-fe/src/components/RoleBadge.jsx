
export default function RoleBadge({ role }) {
  const scheme = {
    Requester: "bg-sky-100 text-sky-700 border-sky-300",
    Supervisor: "bg-amber-100 text-amber-700 border-amber-300",
    Manager: "bg-emerald-100 text-emerald-700 border-emerald-300",
    Finance: "bg-fuchsia-100 text-fuchsia-700 border-fuchsia-300",
  }[role] || "bg-gray-100 text-gray-700 border-gray-300";

  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium ${scheme}`}>
      {role}
    </span>
  );
}
