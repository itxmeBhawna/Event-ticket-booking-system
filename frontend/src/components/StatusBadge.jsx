const styles = {
  upcoming: "bg-emerald-100 text-emerald-800",
  "sold out": "bg-rose-100 text-rose-800",
  started: "bg-stone-200 text-stone-700",
  confirmed: "bg-emerald-100 text-emerald-800",
  cancelled: "bg-stone-200 text-stone-600",
};

export default function StatusBadge({ status }) {
  const label = status.toLowerCase();
  return (
    <span className={`inline-flex rounded-full px-3 py-1 text-[11px] font-bold uppercase tracking-[0.12em] ${styles[label] || "bg-stone-100 text-stone-700"}`}>
      {status}
    </span>
  );
}
