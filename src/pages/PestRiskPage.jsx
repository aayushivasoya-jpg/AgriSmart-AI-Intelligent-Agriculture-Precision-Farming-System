import { useState } from "react";
import { ShieldAlert } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { CROP_CATEGORIES } from "../data/crops";
import { useLanguage } from "../context/LanguageContext";

export default function PestRiskPage() {
  const { tOpt } = useLanguage();
  const [form, setForm] = useState({
    crop: "Tomato",
    temperature: "27",
    humidity: "84",
    rainfall_mm: "18",
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/pest-risk/predict", form);
      setResult(res.data.assessment);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const badgeStyle = (level) => {
    if (level === "High") return "bg-rose-100 text-rose-800 border-rose-200";
    if (level === "Medium") return "bg-amber-100 text-amber-800 border-amber-200";
    return "bg-emerald-100 text-emerald-800 border-emerald-200";
  };

  return (
    <Layout title="AI Pest & Disease Risk Prediction" subtitle="Early warning pest & fungal outbreak estimation from weather conditions">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-amber-600" /> Environmental Parameters
          </h3>
          <AlertBanner type="error" message={error} />
          <form onSubmit={handleSubmit} className="space-y-3 mt-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Crop</label>
              <select value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })} className="input-agri">
                {CROP_CATEGORIES.map((cat) => (
                  <optgroup key={cat.group} label={tOpt(cat.group)}>
                    {cat.items.map((c) => <option key={c} value={c}>{tOpt(c)}</option>)}
                  </optgroup>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Temperature (°C)</label>
              <input type="number" step="0.1" required value={form.temperature} onChange={(e) => setForm({ ...form, temperature: e.target.value })} className="input-agri" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Humidity (%)</label>
              <input type="number" step="0.1" min="0" max="100" required value={form.humidity} onChange={(e) => setForm({ ...form, humidity: e.target.value })} className="input-agri" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Rainfall (mm)</label>
              <input type="number" step="0.1" min="0" required value={form.rainfall_mm} onChange={(e) => setForm({ ...form, rainfall_mm: e.target.value })} className="input-agri" />
            </div>
            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "Assessing Risk..." : "Assess Pest & Disease Risk"}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2">
          {result ? (
            <div className="card-agri p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">Estimated Risk Level for {tOpt(result.crop)}</p>
                  <h2 className="text-3xl font-extrabold text-slate-900 dark:text-white mt-1">{result.risk_level} Risk</h2>
                </div>
                <span className={`px-4 py-1.5 rounded-full text-sm font-bold border ${badgeStyle(result.risk_level)}`}>
                  Score: {result.risk_score}/100
                </span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800">
                  <p className="text-xs text-slate-500">Fungal Risk Index</p>
                  <p className="text-xl font-bold text-slate-900 dark:text-white">{result.fungal_risk_score}/100</p>
                </div>
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800">
                  <p className="text-xs text-slate-500">Insect Pest Index</p>
                  <p className="text-xl font-bold text-slate-900 dark:text-white">{result.insect_risk_score}/100</p>
                </div>
              </div>

              <div className="p-4 rounded-xl bg-amber-50/70 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800">
                <p className="text-xs font-bold uppercase text-amber-800 dark:text-amber-300 mb-1">Potential Threats</p>
                <ul className="list-disc pl-5 text-sm text-slate-700 dark:text-slate-200 space-y-1">
                  {result.likely_threats.map((th, i) => <li key={i}>{th}</li>)}
                </ul>
              </div>

              <div className="p-4 rounded-xl bg-emerald-50/70 dark:bg-emerald-900/20 border border-emerald-200 dark:border-emerald-800">
                <p className="text-xs font-bold uppercase text-emerald-800 dark:text-emerald-300 mb-1">Prevention Recommendations</p>
                <p className="text-sm text-slate-700 dark:text-slate-200">{result.prevention_recommendations}</p>
              </div>

              <p className="text-xs text-slate-400 italic">{result.disclaimer}</p>
            </div>
          ) : (
            <div className="card-agri p-10 text-center text-sm text-slate-500">
              Enter crop and weather parameters to generate an early-warning pest and disease risk estimate.
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
