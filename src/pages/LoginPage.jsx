import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Globe, Leaf, Lock, Mail } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import { getErrorMessage } from "../api/client";
import AlertBanner from "../components/AlertBanner";

export default function LoginPage() {
  const { login } = useAuth();
  const { lang, setLang, t, languages } = useLanguage();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const loggedUser = await login(email, password);
      if (loggedUser.role === "admin") navigate("/admin");
      else if (loggedUser.role === "expert") navigate("/expert");
      else navigate("/dashboard");
    } catch (err) {
      setError(getErrorMessage(err, "Login failed"));
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail, demoPass) => {
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-emerald-50 via-white to-lime-50 p-4">
      <div className="w-full max-w-md card-agri p-8 space-y-6">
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
          <div className="w-14 h-14 mx-auto rounded-2xl bg-gradient-to-br from-emerald-600 to-green-700 flex items-center justify-center text-white shadow-md">
            <Leaf className="w-7 h-7" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">AgriSmart AI</h1>
          <p className="text-sm text-slate-500">{t("appTagline")}</p>
        </div>

        <AlertBanner type="error" message={error} />

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">{t("emailLabel")}</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3 pointer-events-none" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="farmer@agrismart.ai"
                className="input-agri !pl-10"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">{t("passwordLabel")}</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3 pointer-events-none" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="input-agri !pl-10"
              />
            </div>
          </div>

          <div className="flex justify-end">
            <Link to="/forgot-password" className="text-xs font-semibold text-emerald-700 hover:underline">
              Forgot Password?
            </Link>
          </div>

          <button type="submit" disabled={loading} className="btn-agri w-full">
            {loading ? "..." : t("signInBtn")}
          </button>
        </form>

        <div className="pt-2 border-t border-slate-100 space-y-2">
          <p className="text-xs font-medium text-slate-500 text-center">{t("quickDemo")}</p>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              onClick={() => fillDemo("farmer@agrismart.ai", "farmer123")}
              className="px-2 py-2 rounded-xl border border-emerald-200 bg-emerald-50/70 text-[11px] font-semibold text-emerald-800 hover:bg-emerald-100 transition"
            >
              Farmer
            </button>
            <button
              type="button"
              onClick={() => fillDemo("expert@agrismart.ai", "expert123")}
              className="px-2 py-2 rounded-xl border border-sky-200 bg-sky-50/70 text-[11px] font-semibold text-sky-800 hover:bg-sky-100 transition"
            >
              Expert
            </button>
            <button
              type="button"
              onClick={() => fillDemo("admin@agrismart.ai", "admin123")}
              className="px-2 py-2 rounded-xl border border-slate-200 bg-slate-50 text-[11px] font-semibold text-slate-700 hover:bg-slate-100 transition"
            >
              Admin
            </button>
          </div>
        </div>

        <p className="text-center text-sm text-slate-600">
          {t("newHere")}{" "}
          <Link to="/register" className="font-semibold text-emerald-700 hover:underline">
            {t("createFarmerAcc")}
          </Link>
        </p>
      </div>
    </div>
  );
}
