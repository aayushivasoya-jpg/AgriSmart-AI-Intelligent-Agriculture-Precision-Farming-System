import { useEffect, useState } from "react";
import { FileText, Printer } from "lucide-react";
import Layout from "../components/Layout";
import api from "../api/client";

export default function ReportsPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/reports/summary").then((r) => setData(r.data)).catch(() => {});
  }, []);

  return (
    <Layout title="Farm Performance & PDF Reports" subtitle="Generate and print complete farm, soil, yield, disease, and profit reports">
      <div className="space-y-6">
        <div className="card-agri p-5 flex items-center justify-between no-print">
          <div className="flex items-center gap-3">
            <FileText className="w-5 h-5 text-emerald-600" />
            <p className="text-sm font-semibold text-slate-800 dark:text-slate-200">
              Complete Farm Intelligence Summary Report
            </p>
          </div>
          <button onClick={() => window.print()} className="btn-agri">
            <Printer className="w-4 h-4" /> Download / Print PDF
          </button>
        </div>

        {data && (
          <div className="card-agri p-8 space-y-6">
            <div className="border-b border-slate-200 dark:border-slate-700 pb-4 flex justify-between items-start">
              <div>
                <h2 className="text-2xl font-extrabold text-emerald-800 dark:text-emerald-400">AgriSmart AI Farm Report</h2>
                <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">
                  Farmer: <strong>{data.farmer?.full_name}</strong> ({data.farmer?.email}) · {data.farmer?.location}
                </p>
              </div>
              <span className="text-xs text-slate-500">Farm Size: {data.farmer?.farm_size_hectares} ha</span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-center">
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
                <p className="text-xs text-slate-500">Crop Predictions</p>
                <p className="text-xl font-bold">{data.crop_predictions?.length || 0}</p>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
                <p className="text-xs text-slate-500">Yield Forecasts</p>
                <p className="text-xl font-bold">{data.yield_predictions?.length || 0}</p>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
                <p className="text-xs text-slate-500">Disease Scans</p>
                <p className="text-xl font-bold">{data.disease_reports?.length || 0}</p>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
                <p className="text-xs text-slate-500">Profit Reports</p>
                <p className="text-xl font-bold">{data.profit_reports?.length || 0}</p>
              </div>
            </div>

            <div>
              <h3 className="font-bold text-slate-900 dark:text-white mb-2">Recent Yield & Production Forecasts</h3>
              <table className="w-full text-xs text-left border border-slate-200 dark:border-slate-700">
                <thead className="bg-slate-50 dark:bg-slate-800">
                  <tr>
                    <th className="p-2">Crop</th>
                    <th className="p-2">Region / Season</th>
                    <th className="p-2">Yield (t/ha)</th>
                    <th className="p-2">Total Tons</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {data.yield_predictions?.slice(0, 6).map((y) => (
                    <tr key={y.id}>
                      <td className="p-2 font-semibold">{y.crop}</td>
                      <td className="p-2">{y.region} ({y.season})</td>
                      <td className="p-2">{y.predicted_yield_ton_per_ha}</td>
                      <td className="p-2 font-bold">{y.total_expected_production_tons}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div>
              <h3 className="font-bold text-slate-900 dark:text-white mb-2">Disease & Fertilizer Summary</h3>
              <ul className="list-disc pl-5 text-xs space-y-1 text-slate-700 dark:text-slate-300">
                {data.disease_reports?.slice(0, 5).map((d) => (
                  <li key={d.id}>
                    <strong>{d.crop_type || "Crop"}:</strong> {d.detected_disease} ({d.confidence}% confidence, Severity: {d.severity})
                  </li>
                ))}
                {data.fertilizer_recommendations?.slice(0, 5).map((f) => (
                  <li key={`f-${f.id}`}>
                    <strong>Fertilizer ({f.crop}):</strong> {f.recommended_fertilizer} — {f.dosage_kg_per_ha} kg/ha
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
