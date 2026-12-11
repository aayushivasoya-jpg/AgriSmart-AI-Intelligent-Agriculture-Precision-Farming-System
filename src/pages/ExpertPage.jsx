import { useEffect, useState } from "react";
import { Send, Stethoscope } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";

export default function ExpertPage() {
  const [cases, setCases] = useState({ diseases: [], crops: [], reviews: [] });
  const [targetType, setTargetType] = useState("disease_report");
  const [targetId, setTargetId] = useState("");
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadCases = () => {
    api
      .get("/expert/cases")
      .then((r) => setCases(r.data))
      .catch((err) => setError(getErrorMessage(err)));
  };

  useEffect(() => {
    loadCases();
  }, []);

  const submitReview = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    try {
      await api.post("/expert/reviews", {
        target_type: targetType,
        target_id: parseInt(targetId, 10) || 1,
        advisory_note: note,
      });
      setSuccess("Expert advisory note published.");
      setNote("");
      loadCases();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  return (
    <Layout title="Agriculture Expert Advisory Console" subtitle="Review farmer disease scans & crop analyses and issue verified guidance">
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />
        <AlertBanner type="success" message={success} />

        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <Stethoscope className="w-5 h-5 text-emerald-600" /> Publish Expert Agronomy Note
          </h3>
          <form onSubmit={submitReview} className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <select value={targetType} onChange={(e) => setTargetType(e.target.value)} className="input-agri">
              <option value="disease_report">Disease Report</option>
              <option value="crop_prediction">Crop Recommendation</option>
            </select>
            <input
              type="number"
              min="1"
              required
              placeholder="Record ID (e.g., 1)"
              value={targetId}
              onChange={(e) => setTargetId(e.target.value)}
              className="input-agri"
            />
            <input
              type="text"
              required
              placeholder="Enter verified agronomy recommendation..."
              value={note}
              onChange={(e) => setNote(e.target.value)}
              className="input-agri md:col-span-2"
            />
            <button type="submit" className="btn-agri md:col-span-4 sm:w-56">
              <Send className="w-4 h-4" /> Publish Advisory
            </button>
          </form>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-3">Recent Farmer Disease Cases</h3>
            <div className="space-y-2 max-h-72 overflow-y-auto text-xs">
              {cases.diseases.map((d) => (
                <div key={d.id} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 flex justify-between items-center">
                  <div>
                    <p className="font-bold">#{d.id} · {d.farmer_name} ({d.farmer_location})</p>
                    <p className="text-slate-600 dark:text-slate-300">{d.detected_disease} ({d.confidence}%)</p>
                  </div>
                  <button
                    onClick={() => {
                      setTargetType("disease_report");
                      setTargetId(String(d.id));
                    }}
                    className="text-emerald-700 font-semibold hover:underline"
                  >
                    Select
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-3">Published Expert Advisories</h3>
            <div className="space-y-2 max-h-72 overflow-y-auto text-xs">
              {cases.reviews.length === 0 ? (
                <p className="text-slate-500">No expert advisories published yet.</p>
              ) : (
                cases.reviews.map((r) => (
                  <div key={r.id} className="p-3 rounded-xl bg-emerald-50/70 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-800">
                    <p className="font-bold text-emerald-800 dark:text-emerald-300">
                      {r.expert_name} · {r.target_type} #{r.target_id}
                    </p>
                    <p className="text-slate-700 dark:text-slate-200 mt-1">{r.advisory_note}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
