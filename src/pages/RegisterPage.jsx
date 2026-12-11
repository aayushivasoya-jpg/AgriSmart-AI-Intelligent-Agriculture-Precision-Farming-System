import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Globe, Leaf } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import { getErrorMessage } from "../api/client";
import AlertBanner from "../components/AlertBanner";

export default function RegisterPage() {
  const { register } = useAuth();
  const { lang, setLang, t, languages } = useLanguage();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
    phone: "",
    location: "Gujarat, India",
    farm_size_hectares: "3.0",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register({
        ...form,
        farm_size_hectares: parseFloat(form.farm_size_hectares) || 2.5,
      });
      navigate("/dashboard");
    } catch (err) {
      setError(getErrorMessage(err, "Registration failed"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-emerald-50 via-white to-lime-50 p-4">
      <div className="w-full max-w-lg card-agri p-8 space-y-6">
        <div className="flex justify-end">
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-emerald-50 border border-emerald-200 text-xs">
            <Globe className="w-3.5 h-3.5 text-emerald-600" />
            <select
              value={lang}
              onChange={(e) => setLang(e.target.value)}
              className="bg-transparent focus:outline-none font-semibold text-slate-800 cursor-pointer"
            >
              {languages.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.native} ({l.name})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-2xl bg-emerald-600 flex items-center justify-center text-white">
            <Leaf className="w-6 h-6" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{t("registerTitle")}</h1>
          <p className="text-sm text-slate-500">{t("registerSub")}</p>
        </div>

        <AlertBanner type="error" message={error} />

        <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 mb-1">{t("fullNameLabel")}</label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder="Ramesh Patel"
              className="input-agri"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 mb-1">{t("emailLabel")}</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              placeholder="ramesh@farm.in"
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">{t("passwordLabel")}</label>
            <input
              type="password"
              required
              minLength={6}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">{t("phoneLabel")}</label>
            <input
              type="text"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              placeholder="+91 9876543210"
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">{t("locationLabel")}</label>
            <input
              type="text"
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              placeholder="e.g., Anand, Gujarat, India"
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">{t("farmSizeLabel")}</label>
            <input
              type="number"
              step="0.1"
              min="0.1"
              value={form.farm_size_hectares}
              onChange={(e) => setForm({ ...form, farm_size_hectares: e.target.value })}
              className="input-agri"
            />
          </div>

          <button type="submit" disabled={loading} className="btn-agri sm:col-span-2 mt-2">
            {loading ? "..." : t("registerBtn")}
          </button>
        </form>

        <p className="text-center text-sm text-slate-600">
          {t("alreadyAcc")}{" "}
          <Link to="/login" className="font-semibold text-emerald-700 hover:underline">
            {t("signInBtn")}
          </Link>
        </p>
      </div>
    </div>
  );
}
