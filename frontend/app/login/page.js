"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { apiPost } from "@/services/apiService";

export default function LoginPage() {
  const [mode, setMode] = useState("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const router = useRouter();
  const { signIn } = useAuth();

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      if (mode === "register") {
        await apiPost("/auth/register", { username, email, password });
      }
      const response = await apiPost("/auth/login", { username, password });
      signIn(response.accessToken, response.refreshToken, response.username || username);
      router.push("/dashboard");
    } catch (err) {
      const detail = err.response?.data?.detail;
      const validationMessage = Array.isArray(detail)
        ? detail.map((item) => `${item.loc?.slice(1).join(".")}: ${item.msg}`).join("; ")
        : null;
      setError(err.response?.data?.message || validationMessage || "Nu am putut continua autentificarea.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top_left,#dc2626_0,#7f1d1d_28%,#111827_62%,#020617_100%)] px-4 py-10 text-white">
      <div className="mx-auto flex min-h-[calc(100vh-5rem)] w-full max-w-6xl items-center justify-between gap-10">
        <section className="hidden max-w-xl lg:block">
          <p className="mb-4 text-sm font-bold uppercase tracking-[0.35em] text-red-100">Monopoly Timisoara</p>
          <h1 className="text-6xl font-black leading-none tracking-tight">
            Orasul devine tabla ta de joc.
          </h1>
          <p className="mt-6 max-w-lg text-lg leading-8 text-red-50/80">
            Creeaza un lobby cu prieteni sau porneste instant o partida cu boti. Backend-ul tine regulile, tura si banii in sincron.
          </p>
        </section>

        <section className="mx-auto w-full max-w-md rounded-2xl border border-white/15 bg-white/95 p-8 text-slate-950 shadow-2xl backdrop-blur">
          <div className="mb-6 grid grid-cols-2 rounded-xl bg-slate-100 p-1">
            <button
              type="button"
              onClick={() => setMode("login")}
              className={`rounded-lg px-4 py-2 text-sm font-bold transition ${mode === "login" ? "bg-slate-950 text-white shadow" : "text-slate-500"}`}
            >
              Login
            </button>
            <button
              type="button"
              onClick={() => setMode("register")}
              className={`rounded-lg px-4 py-2 text-sm font-bold transition ${mode === "register" ? "bg-slate-950 text-white shadow" : "text-slate-500"}`}
            >
              Cont nou
            </button>
          </div>

          <h2 className="text-3xl font-black">{mode === "login" ? "Bine ai revenit" : "Intra in joc"}</h2>
          <p className="mt-2 text-sm text-slate-500">
            {mode === "login" ? "Conecteaza-te cu username si parola." : "Creeaza contul cu username, email si parola."}
          </p>

          {error && (
            <div className="mt-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 flex flex-col gap-4">
            <label className="text-sm font-bold text-slate-700">
              Username
              <input
                type="text"
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                placeholder="Jucator1"
                required
                className="mt-2 w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-slate-950 outline-none transition focus:border-red-500 focus:ring-4 focus:ring-red-100"
              />
            </label>

            {mode === "register" && (
              <label className="text-sm font-bold text-slate-700">
                Email
                <input
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="jucator@email.com"
                  required
                  className="mt-2 w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-slate-950 outline-none transition focus:border-red-500 focus:ring-4 focus:ring-red-100"
                />
              </label>
            )}

            <label className="text-sm font-bold text-slate-700">
              Parola
              <input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="parola123"
                required
                minLength={mode === "register" ? 6 : 1}
                className="mt-2 w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-slate-950 outline-none transition focus:border-red-500 focus:ring-4 focus:ring-red-100"
              />
            </label>

            <button
              type="submit"
              disabled={isLoading}
              className="mt-2 rounded-xl bg-red-600 px-4 py-3 font-black text-white shadow-lg shadow-red-600/25 transition hover:bg-red-700 disabled:cursor-not-allowed disabled:bg-red-300"
            >
              {isLoading ? "Se conecteaza..." : mode === "login" ? "Intra in lobby" : "Creeaza cont"}
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
