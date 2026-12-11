import { useEffect, useState } from "react";
import { Database, Plus, ShieldCheck, Trash2, UserPlus, Users } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";

export default function AdminPage() {
  const { t } = useLanguage();
  const [overview, setOverview] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [newUser, setNewUser] = useState({
    full_name: "",
    email: "",
    password: "",
    role: "farmer",
    phone: "",
    location: "Gujarat, India",
    farm_size_hectares: "3.0",
  });

  const [newCrop, setNewCrop] = useState({
    name: "",
    season: "Kharif",
    ideal_n_min: "50",
    ideal_n_max: "90",
    ideal_p_min: "30",
    ideal_p_max: "60",
    ideal_k_min: "30",
    ideal_k_max: "60",
    ideal_ph_min: "6.0",
    ideal_ph_max: "7.2",
    water_requirement_mm: "650",
    description: "",
  });

  const loadOverview = () => {
    api
      .get("/admin/overview")
      .then((res) => setOverview(res.data))
      .catch((err) => setError(getErrorMessage(err)));
  };

  useEffect(() => {
    loadOverview();
  }, []);

  const createUser = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    try {
      const res = await api.post("/admin/users", newUser);
      setSuccess(`Created ${res.data.user.role} login: ${res.data.user.email}`);
      setNewUser({
        full_name: "",
        email: "",
        password: "",
        role: "farmer",
        phone: "",
        location: "Gujarat, India",
        farm_size_hectares: "3.0",
      });
      loadOverview();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const toggleUser = async (id) => {
    setError("");
    try {
      await api.patch(`/admin/users/${id}/toggle`);
      loadOverview();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const addCrop = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    try {
      await api.post("/admin/crops", newCrop);
      setSuccess(`Added '${newCrop.name}' to crop catalog.`);
      setNewCrop({ ...newCrop, name: "", description: "" });
      loadOverview();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const deleteCrop = async (id) => {
    try {
      await api.delete(`/admin/crops/${id}`);
      loadOverview();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  return (
    <Layout title={t("adminTitle")} subtitle={t("adminSub")}>
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />
        <AlertBanner type="success" message={success} />

        {/* Create New Farmer / Admin Login Account */}
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <UserPlus className="w-5 h-5 text-emerald-600" /> {t("createLoginTitle")}
          </h3>
          <form onSubmit={createUser} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <input
              type="text"
              required
              placeholder={t("fullNameLabel")}
              value={newUser.full_name}
              onChange={(e) => setNewUser({ ...newUser, full_name: e.target.value })}
              className="input-agri"
            />
            <input
              type="email"
              required
              placeholder={t("emailLabel")}
              value={newUser.email}
              onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
              className="input-agri"
            />
            <input
              type="password"
              required
              minLength={6}
              placeholder={`${t("passwordLabel")} (min 6)`}
              value={newUser.password}
              onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
              className="input-agri"
            />
            <select
              value={newUser.role}
              onChange={(e) => setNewUser({ ...newUser, role: e.target.value })}
              className="input-agri"
            >
              <option value="farmer">{t("roleFarmer")}</option>
              <option value="expert">Agriculture Expert</option>
              <option value="admin">{t("roleAdmin")}</option>
            </select>
            <input
              type="text"
              placeholder={t("phoneLabel")}
              value={newUser.phone}
              onChange={(e) => setNewUser({ ...newUser, phone: e.target.value })}
              className="input-agri"
            />
            <input
              type="text"
              placeholder={t("locationLabel")}
              value={newUser.location}
              onChange={(e) => setNewUser({ ...newUser, location: e.target.value })}
              className="input-agri"
            />
            <input
              type="number"
              step="0.1"
              min="0.1"
              placeholder={t("farmSizeLabel")}
              value={newUser.farm_size_hectares}
              onChange={(e) => setNewUser({ ...newUser, farm_size_hectares: e.target.value })}
              className="input-agri"
            />
            <button type="submit" className="btn-agri">
              <UserPlus className="w-4 h-4" /> {t("createAccountBtn")}
            </button>
          </form>
        </div>

        {/* Users Table */}
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Users className="w-5 h-5 text-emerald-600" /> {t("registeredUsersTitle")}
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                <tr>
                  <th className="px-3 py-2.5">{t("nameCol")}</th>
                  <th className="px-3 py-2.5">{t("emailCol")}</th>
                  <th className="px-3 py-2.5">{t("roleCol")}</th>
                  <th className="px-3 py-2.5">{t("locationCol")}</th>
                  <th className="px-3 py-2.5">{t("status")}</th>
                  <th className="px-3 py-2.5">{t("action")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {overview?.users?.map((u) => (
                  <tr key={u.id}>
                    <td className="px-3 py-2.5 font-semibold text-slate-900">{u.full_name}</td>
                    <td className="px-3 py-2.5 text-slate-600">{u.email}</td>
                    <td className="px-3 py-2.5 uppercase text-xs font-bold text-emerald-700">{u.role}</td>
                    <td className="px-3 py-2.5 text-slate-600">{u.location}</td>
                    <td className="px-3 py-2.5">
                      <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${u.is_active ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {u.is_active ? t("activeBadge") : t("disabledBadge")}
                      </span>
                    </td>
                    <td className="px-3 py-2.5">
                      <button
                        onClick={() => toggleUser(u.id)}
                        className="text-xs font-semibold text-emerald-700 hover:underline"
                      >
                        {u.is_active ? t("deactivateBtn") : t("activateBtn")}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Crop Catalog & Datasets */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card-agri p-6 space-y-4">
            <h3 className="font-bold text-slate-900 flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-emerald-600" /> {t("cropCatalogTitle")}
            </h3>
            <form onSubmit={addCrop} className="grid grid-cols-2 gap-2.5">
              <input
                type="text"
                required
                placeholder={t("crop")}
                value={newCrop.name}
                onChange={(e) => setNewCrop({ ...newCrop, name: e.target.value })}
                className="input-agri"
              />
              <input
                type="text"
                required
                placeholder={t("season")}
                value={newCrop.season}
                onChange={(e) => setNewCrop({ ...newCrop, season: e.target.value })}
                className="input-agri"
              />
              <input
                type="number"
                required
                placeholder={t("waterMm")}
                value={newCrop.water_requirement_mm}
                onChange={(e) => setNewCrop({ ...newCrop, water_requirement_mm: e.target.value })}
                className="input-agri"
              />
              <button type="submit" className="btn-agri">
                <Plus className="w-4 h-4" /> {t("addCropBtn")}
              </button>
            </form>

            <div className="divide-y divide-slate-100 max-h-60 overflow-y-auto">
              {overview?.crops?.map((c) => (
                <div key={c.id} className="py-2.5 flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-sm text-slate-900">{c.name}</p>
                    <p className="text-xs text-slate-500">{c.season} · {c.water_requirement_mm} mm</p>
                  </div>
                  <button onClick={() => deleteCrop(c.id)} className="p-1.5 text-rose-600 hover:bg-rose-50 rounded-lg">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="card-agri p-6 space-y-4">
            <h3 className="font-bold text-slate-900 flex items-center gap-2">
              <Database className="w-5 h-5 text-emerald-600" /> {t("datasetsLogsTitle")}
            </h3>
            <div className="space-y-2">
              {overview?.datasets?.map((ds) => (
                <div key={ds.name} className="p-3 rounded-xl bg-emerald-50/50 border border-emerald-100 flex justify-between items-center text-sm">
                  <div>
                    <p className="font-semibold text-slate-900">{ds.name}</p>
                    <p className="text-xs text-slate-500">{ds.rows} rows · {ds.size_kb} KB</p>
                  </div>
                  <span className="text-xs font-semibold text-emerald-700">{ds.columns.length} cols</span>
                </div>
              ))}
            </div>

            <div className="pt-2">
              <p className="text-xs font-bold uppercase text-slate-500 mb-2">{t("recentActivityTitle")}</p>
              <div className="max-h-48 overflow-y-auto space-y-1.5 text-xs">
                {overview?.logs?.slice(0, 12).map((l) => (
                  <div key={l.id} className="px-3 py-2 rounded-lg bg-slate-50 flex justify-between gap-2">
                    <span className="font-semibold text-slate-800">{l.action}</span>
                    <span className="text-slate-500 truncate">{l.details}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
