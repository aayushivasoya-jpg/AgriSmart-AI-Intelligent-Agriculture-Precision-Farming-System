import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { KeyRound, Leaf } from "lucide-react";
import api, { getErrorMessage } from "../api/client";
import AlertBanner from "../components/AlertBanner";

export default function ForgotPasswordPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  const requestToken = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setLoading(true);
    try {
      const res = await api.post("/auth/forgot-password", { email });
      setResetToken(res.data.reset_token);
      setSuccess(res.data.message);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const resetNow = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setLoading(true);
    try {
      const res = await api.post(
        "/auth/reset-password",
        { new_password: newPassword },
        { headers: { Authorization: `Bearer ${resetToken}` } }
      );
      setSuccess(res.data.message);
      setTimeout(() => navigate("/login"), 1200);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-emerald-50 via-white to-lime-50 p-4">
      <div className="w-full max-w-md card-agri p-8 space-y-5">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-2xl bg-emerald-600 text-white flex items-center justify-center">
            <KeyRound className="w-6 h-6" />
          </div>
          <h1 className="text-xl font-bold text-slate-900">Reset Password</h1>
          <p className="text-xs text-slate-500">Enter your registered email to reset your password</p>
        </div>

        <AlertBanner type="error" message={error} />
        <AlertBanner type="success" message={success} />

        {!resetToken ? (
          <form onSubmit={requestToken} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Registered Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="farmer@agrismart.ai"
                className="input-agri"
              />
            </div>
            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "Verifying..." : "Verify Email & Continue"}
            </button>
          </form>
        ) : (
          <form onSubmit={resetNow} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">New Password (min 6 chars)</label>
              <input
                type="password"
                required
                minLength={6}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="input-agri"
              />
            </div>
            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "Updating..." : "Update Password"}
            </button>
          </form>
        )}

        <p className="text-center text-sm">
          <Link to="/login" className="font-semibold text-emerald-700 hover:underline inline-flex items-center gap-1">
            <Leaf className="w-3.5 h-3.5" /> Back to Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
