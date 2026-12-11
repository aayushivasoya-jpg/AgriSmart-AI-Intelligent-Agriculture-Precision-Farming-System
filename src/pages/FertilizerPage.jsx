import { useEffect, useState } from "react";
import { FlaskConical } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";
import { CROP_CATEGORIES } from "../data/crops";

const SOILS = ["Loamy", "Sandy", "Clayey", "Black", "Red", "Alluvial"];

export default function FertilizerPage() {
  const { t, tOpt } = useLanguage();
  const [form, setForm] = useState({
    crop: "Wheat",
    soil_type: "Loamy",
    nitrogen: "28",
    phosphorus: "48",
    potassium: "45",
    ph: "6.5",
    moisture: "46",
  });
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchHistory = () => {
    api.get("/fertilizer/history").then((r) => setHistory(r.data.history)).catch(() => {});
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/fertilizer/recommend", form);
      setResult(res.data.recommendation);
      fetchHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title={t("fertTitle")} subtitle={t("fertSub")}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <FlaskConical className="w-5 h-5 text-emerald-600" /> {t("soilNutrientTest")}
          </h3>
          <AlertBanner type="error" message={error} />
          <form onSubmit={handleSubmit} className="space-y-3 mt-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("crop")}</label>
              <select value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })} className="input-agri">
                {CROP_CATEGORIES.map((cat) => (
                  <optgroup key={cat.group} label={tOpt(cat.group)}>
                    {cat.items.map((c) => <option key={c} value={c}>{tOpt(c)}</option>)}
                  </optgroup>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("soilType")}</label>
              <select value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })} className="input-agri">
                {SOILS.map((s) => <option key={s} value={s}>{tOpt(s)}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("nitrogen")}</label>
                <input type="number" min="0" max="200" required value={form.nitrogen} onChange={(e) => setForm({ ...form, nitrogen: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("phosphorus")}</label>
                <input type="number" min="0" max="200" required value={form.phosphorus} onChange={(e) => setForm({ ...form, phosphorus: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("potassium")}</label>
                <input type="number" min="0" max="250" required value={form.potassium} onChange={(e) => setForm({ ...form, potassium: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("soilPh")}</label>
                <input type="number" step="0.1" min="3" max="10" required value={form.ph} onChange={(e) => setForm({ ...form, ph: e.target.value })} className="input-agri" />
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("moisture")}</label>
              <input type="number" min="0" max="100" required value={form.moisture} onChange={(e) => setForm({ ...form, moisture: e.target.value })} className="input-agri" />
            </div>
            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "..." : t("recommendFert")}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2 space-y-6">
          {result && (
            <div className="card-agri p-6 space-y-4 bg-gradient-to-br from-amber-50/50 to-white border-amber-200">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="text-xs font-semibold uppercase text-amber-700">Recommended Fertilizer</p>
                  <h2 className="text-3xl font-extrabold text-slate-900 mt-1">{result.recommended_fertilizer}</h2>
                </div>
                <div className="px-4 py-2 rounded-2xl bg-emerald-600 text-white text-center">
                  <p className="text-[11px] uppercase">Suggested Dosage</p>
                  <p className="text-xl font-bold">{result.dosage_kg_per_ha} kg/ha</p>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {Object.entries(result.nutrient_status || {}).map(([k, v]) => (
                  <div key={k} className="p-3 rounded-xl bg-white border border-slate-200">
                    <p className="text-[11px] uppercase font-semibold text-slate-500">{k}</p>
                    <p className="text-xs font-bold text-slate-900 mt-0.5">{v}</p>
                  </div>
                ))}
              </div>

              <div className="p-4 rounded-xl bg-white border border-emerald-100">
                <p className="text-xs font-bold uppercase text-emerald-800 mb-1">Application Guide</p>
                <p className="text-sm text-slate-700">{result.application_guide}</p>
              </div>
            </div>
          )}

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("fertHistory")}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                  <tr>
                    <th className="px-3 py-2.5">{t("crop")}</th>
                    <th className="px-3 py-2.5">{t("soilType")}</th>
                    <th className="px-3 py-2.5">NPK</th>
                    <th className="px-3 py-2.5">{t("fertilizer")}</th>
                    <th className="px-3 py-2.5">{t("dosage")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td className="px-3 py-2.5 font-semibold text-slate-900">{tOpt(h.crop)}</td>
                      <td className="px-3 py-2.5 text-slate-600">{tOpt(h.soil_type)}</td>
                      <td className="px-3 py-2.5 text-slate-600">{h.nitrogen}/{h.phosphorus}/{h.potassium}</td>
                      <td className="px-3 py-2.5 font-semibold text-emerald-700">{h.recommended_fertilizer}</td>
                      <td className="px-3 py-2.5">{h.dosage_kg_per_ha} kg/ha</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
