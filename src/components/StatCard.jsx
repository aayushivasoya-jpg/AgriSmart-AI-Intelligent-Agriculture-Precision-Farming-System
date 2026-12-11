export default function StatCard({ title, value, subtitle, icon: Icon, accent = "emerald" }) {
  const colors = {
    emerald: "bg-emerald-50 text-emerald-700 border-emerald-200",
    amber: "bg-amber-50 text-amber-700 border-amber-200",
    sky: "bg-sky-50 text-sky-700 border-sky-200",
    rose: "bg-rose-50 text-rose-700 border-rose-200",
    lime: "bg-lime-50 text-lime-700 border-lime-200",
  };

  return (
    <div className="card-agri p-5 flex items-start justify-between gap-4">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{title}</p>
        <p className="text-2xl font-bold text-slate-900 mt-1">{value}</p>
        {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
      </div>
      {Icon && (
        <div className={`p-3 rounded-xl border ${colors[accent] || colors.emerald}`}>
          <Icon className="w-5 h-5" />
        </div>
      )}
    </div>
  );
}
