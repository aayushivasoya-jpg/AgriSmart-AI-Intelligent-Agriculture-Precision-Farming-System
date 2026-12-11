import { useEffect, useState } from "react";
import { ExternalLink, Landmark } from "lucide-react";
import Layout from "../components/Layout";
import api from "../api/client";

const CATEGORIES = ["All", "Income Support", "Crop Insurance", "Soil Health", "Irrigation & Water", "Market Access", "Credit & Finance"];

export default function SchemesPage() {
  const [schemes, setSchemes] = useState([]);
  const [category, setCategory] = useState("All");

  const loadSchemes = (cat) => {
    api.get("/schemes", { params: { category: cat } }).then((r) => setSchemes(r.data.schemes || [])).catch(() => {});
  };

  useEffect(() => {
    loadSchemes(category);
  }, [category]);

  return (
    <Layout title="Government Agricultural Schemes" subtitle="Verified Indian agricultural subsidies, insurance, and credit programs">
      <div className="space-y-6">
        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold border transition ${
                category === cat
                  ? "bg-emerald-600 text-white border-emerald-600"
                  : "bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 border-emerald-100 dark:border-slate-800 hover:bg-emerald-50"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {schemes.map((s) => (
            <div key={s.id} className="card-agri p-6 flex flex-col justify-between space-y-4">
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 text-emerald-800">
                    {s.category}
                  </span>
                  <span className="text-[11px] text-slate-400">Updated: {s.last_updated}</span>
                </div>
                <h3 className="font-bold text-slate-900 dark:text-white text-lg flex items-start gap-2">
                  <Landmark className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
                  <span>{s.name}</span>
                </h3>
                <p className="text-xs text-slate-500"><strong>Eligibility:</strong> {s.eligibility}</p>
                <p className="text-sm text-slate-700 dark:text-slate-300">{s.subsidy_details}</p>
              </div>
              <a
                href={s.official_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 hover:underline"
              >
                Official Government Portal <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}
