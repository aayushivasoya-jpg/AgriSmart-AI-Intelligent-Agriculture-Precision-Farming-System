import { useState } from "react";
import { UserCircle } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function ProfilePage() {
  const { user, updateUser } = useAuth();
  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    phone: user?.phone || "",
    location: user?.location || "Gujarat, India",
    farm_size_hectares: String(user?.farm_size_hectares ?? 2.5),
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setLoading(true);
    try {
      const res = await api.put("/auth/profile", form);
      updateUser(res.data.user);
      setSuccess("Profile updated successfully.");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title="User Profile Management" subtitle="Manage your personal details, farm location, and acreage">
      <div className="max-w-xl card-agri p-6 space-y-5">
        <div className="flex items-center gap-3 pb-4 border-b border-slate-100 dark:border-slate-800">
          <div className="p-3 rounded-2xl bg-emerald-100 text-emerald-700">
            <UserCircle className="w-7 h-7" />
          </div>
          <div>
            <h3 className="font-bold text-slate-900 dark:text-white">{user?.full_name}</h3>
            <p className="text-xs text-slate-500">{user?.email} · Role: <span className="uppercase font-semibold">{user?.role}</span></p>
          </div>
        </div>

        <AlertBanner type="error" message={error} />
        <AlertBanner type="success" message={success} />

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Full Name</label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Phone</label>
            <input
              type="text"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Farm Location (State / City / Village)</label>
            <input
              type="text"
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              className="input-agri"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Farm Size (Hectares)</label>
            <input
              type="number"
              step="0.1"
              min="0.1"
              value={form.farm_size_hectares}
              onChange={(e) => setForm({ ...form, farm_size_hectares: e.target.value })}
              className="input-agri"
            />
          </div>
          <button type="submit" disabled={loading} className="btn-agri w-full">
            {loading ? "Saving..." : "Save Profile"}
          </button>
        </form>
      </div>
    </Layout>
  );
}
