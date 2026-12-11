import { useEffect, useState } from "react";
import { Bug, UploadCloud } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";
import { CROP_CATEGORIES } from "../data/crops";

export default function DiseaseDetectionPage() {
  const { t, tOpt } = useLanguage();
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [cropType, setCropType] = useState("Tomato");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchHistory = () => {
    api.get("/disease/history").then((r) => setHistory(r.data.history)).catch(() => {});
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const onFileChange = (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError(t("selectLeafFirst"));
      return;
    }
    setError("");
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("image", file);
      formData.append("crop_type", cropType);
      const res = await api.post("/disease/detect", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data.report);
      fetchHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const severityColor = (sev) => {
    if (sev === "High") return "bg-rose-100 text-rose-800 border-rose-200";
    if (sev === "Moderate") return "bg-amber-100 text-amber-800 border-amber-200";
    return "bg-emerald-100 text-emerald-800 border-emerald-200";
  };

  return (
    <Layout title={t("diseaseTitle")} subtitle={t("diseaseSub")}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Bug className="w-5 h-5 text-emerald-600" /> {t("leafImageUpload")}
          </h3>
          <AlertBanner type="error" message={error} />
          <form onSubmit={handleSubmit} className="space-y-4 mt-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("cropNameOpt")}</label>
              <select
                value={cropType}
                onChange={(e) => setCropType(e.target.value)}
                className="input-agri"
              >
                {CROP_CATEGORIES.map((cat) => (
                  <optgroup key={cat.group} label={tOpt(cat.group)}>
                    {cat.items.map((c) => (
                      <option key={c} value={c}>{tOpt(c)}</option>
                    ))}
                  </optgroup>
                ))}
              </select>
            </div>

            <label className="flex flex-col items-center justify-center border-2 border-dashed border-emerald-300 rounded-2xl p-6 cursor-pointer bg-emerald-50/40 hover:bg-emerald-50 transition text-center">
              {preview ? (
                <img src={preview} alt="Leaf preview" className="w-40 h-40 object-cover rounded-xl shadow-sm" />
              ) : (
                <>
                  <UploadCloud className="w-10 h-10 text-emerald-600 mb-2" />
                  <p className="text-sm font-semibold text-slate-700">{t("clickUploadLeaf")}</p>
                  <p className="text-xs text-slate-500 mt-1">PNG, JPG, JPEG, WEBP (max 10 MB)</p>
                </>
              )}
              <input type="file" accept="image/*" onChange={onFileChange} className="hidden" />
            </label>

            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "..." : t("detectPlantDisease")}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2 space-y-6">
          {result && (
            <div className="card-agri p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">{t("detectedDisease")}</p>
                  <h2 className="text-2xl font-extrabold text-slate-900 mt-0.5">{tOpt(result.detected_disease)}</h2>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`px-3 py-1 rounded-full text-xs font-bold border ${severityColor(result.severity)}`}>
                    {t("severity")}: {tOpt(result.severity)}
                  </span>
                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-600 text-white">
                    {result.confidence}% {t("confidence")}
                  </span>
                </div>
              </div>
              <div className="p-4 rounded-xl bg-emerald-50/60 border border-emerald-100">
                <p className="text-xs font-bold uppercase text-emerald-800 mb-1">Recommended Treatment</p>
                <p className="text-sm text-slate-700">{result.treatment_advice}</p>
              </div>
              {result.prevention_tips && (
                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                  <p className="text-xs font-bold uppercase text-slate-700 mb-1">Prevention Tips</p>
                  <p className="text-sm text-slate-600">{result.prevention_tips}</p>
                </div>
              )}
            </div>
          )}

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("diseaseHistory")}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                  <tr>
                    <th className="px-3 py-2.5">{t("crop")}</th>
                    <th className="px-3 py-2.5">{t("detectedDisease")}</th>
                    <th className="px-3 py-2.5">{t("severity")}</th>
                    <th className="px-3 py-2.5">{t("confidence")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td className="px-3 py-2.5 font-medium text-slate-800">{h.crop_type ? tOpt(h.crop_type) : "—"}</td>
                      <td className="px-3 py-2.5 font-semibold text-slate-900">{tOpt(h.detected_disease)}</td>
                      <td className="px-3 py-2.5">
                        <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${severityColor(h.severity)}`}>
                          {tOpt(h.severity)}
                        </span>
                      </td>
                      <td className="px-3 py-2.5">{h.confidence}%</td>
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
