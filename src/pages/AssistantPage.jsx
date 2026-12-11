import { useEffect, useRef, useState } from "react";
import { Bot, Send, Trash2, User } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";

const QUICK_PROMPTS = [
  "How do I treat tomato early blight organically and chemically?",
  "What is the best split schedule for Urea in irrigated wheat?",
  "How much water does paddy rice need during flowering?",
];

export default function AssistantPage() {
  const { t, currentLanguage } = useLanguage();
  const quickPrompts = [t("qp1"), t("qp2"), t("qp3")];
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    api
      .get("/assistant/history")
      .then((res) => setMessages(res.data.history))
      .catch(() => {});
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (text) => {
    const msg = (text ?? input).trim();
    if (!msg) return;
    setError("");
    setInput("");
    const tempUser = { id: `u-${Date.now()}`, role: "user", message: msg };
    setMessages((prev) => [...prev, tempUser]);
    setLoading(true);
    try {
      const res = await api.post("/assistant/chat", { message: msg, language: currentLanguage.name });
      setMessages((prev) => [...prev, res.data.reply]);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = async () => {
    await api.delete("/assistant/history").catch(() => {});
    setMessages([]);
  };

  return (
    <Layout title="AgriAI Generative Assistant" subtitle="Ask agronomy, soil, pest, and irrigation questions">
      <div className="card-agri flex flex-col h-[calc(100vh-11rem)]">
        <div className="px-6 py-4 border-b border-emerald-100 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-emerald-100 text-emerald-700">
              <Bot className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-bold text-slate-900 text-sm">{t("advisorTitle")}</h3>
              <p className="text-xs text-slate-500">{t("advisorSub")}</p>
            </div>
          </div>
          <button
            onClick={clearHistory}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-600 hover:bg-slate-100"
          >
            <Trash2 className="w-3.5 h-3.5" /> {t("clearChat")}
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-10 space-y-4">
              <p className="text-sm text-slate-500">{t("promptIntro")}</p>
              <div className="flex flex-wrap justify-center gap-2">
                {quickPrompts.map((q) => (
                  <button
                    key={q}
                    onClick={() => sendMessage(q)}
                    className="px-3.5 py-2 rounded-xl bg-emerald-50 border border-emerald-200 text-xs font-medium text-emerald-800 hover:bg-emerald-100 transition"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <div key={m.id} className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              {m.role !== "user" && (
                <div className="w-8 h-8 rounded-xl bg-emerald-600 text-white flex items-center justify-center shrink-0">
                  <Bot className="w-4 h-4" />
                </div>
              )}
              <div
                className={`max-w-2xl rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                  m.role === "user"
                    ? "bg-emerald-600 text-white"
                    : "bg-slate-50 border border-slate-200 text-slate-800"
                }`}
              >
                {m.message}
                {m.provider && m.role !== "user" && (
                  <p className="text-[10px] text-slate-400 mt-2">Source: {m.provider}</p>
                )}
              </div>
              {m.role === "user" && (
                <div className="w-8 h-8 rounded-xl bg-slate-200 text-slate-700 flex items-center justify-center shrink-0">
                  <User className="w-4 h-4" />
                </div>
              )}
            </div>
          ))}
          {loading && <p className="text-xs text-emerald-700 font-medium">AgriSmart AI is thinking...</p>}
          <div ref={endRef} />
        </div>

        <div className="p-4 border-t border-emerald-100 space-y-2">
          <AlertBanner type="error" message={error} />
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex gap-3"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={t("askPlaceholder")}
              className="input-agri flex-1"
            />
            <button type="submit" disabled={loading || !input.trim()} className="btn-agri">
              <Send className="w-4 h-4" />
              {t("send")}
            </button>
          </form>
        </div>
      </div>
    </Layout>
  );
}
