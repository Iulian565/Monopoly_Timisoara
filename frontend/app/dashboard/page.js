"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { apiDelete, apiGet, apiPost } from "@/services/apiService";

export default function DashboardPage() {
  const router = useRouter();
  const { userContext, isLoading: isAuthLoading, signOut } = useAuth();

  const [games, setGames] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isCreating, setIsCreating] = useState("");
  const [joinCode, setJoinCode] = useState("");
  const [error, setError] = useState("");
  const [settings, setSettings] = useState({
    playerCount: 2,
    initialMoney: 1500,
    maxRounds: 25,
    withBots: true,
  });

  const fetchGames = useCallback(async () => {
    try {
      setError("");
      const gamesList = await apiGet("/games/my-games");
      setGames(gamesList);
    } catch (err) {
      setError(err.response?.data?.message || "Nu am putut incarca meciurile.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  const fetchDefaults = useCallback(async () => {
    try {
      const defaults = await apiGet("/game-settings/defaults");
      setSettings((current) => ({ ...current, ...defaults }));
    } catch {
      setError("Setarile default nu au putut fi incarcate, folosesc valorile locale.");
    }
  }, []);

  useEffect(() => {
    if (isAuthLoading) return;
    if (!userContext) {
      router.push("/login");
      return;
    }
    const timer = window.setTimeout(() => {
      fetchDefaults();
      fetchGames();
    }, 0);
    return () => window.clearTimeout(timer);
  }, [fetchDefaults, fetchGames, isAuthLoading, router, userContext]);

  const updateSetting = (field, value) => {
    setSettings((current) => {
      if (field === "playerCount") {
        return { ...current, playerCount: Math.max(2, Math.min(6, Number(value))) };
      }
      return { ...current, [field]: value };
    });
  };

  const validateSettings = () => {
    if (settings.playerCount < 2 || settings.playerCount > 6) return "Numarul de jucatori trebuie sa fie intre 2 si 6.";
    if (settings.initialMoney <= 0) return "Banii initiali trebuie sa fie pozitivi.";
    if (settings.maxRounds <= 0) return "Numarul de runde trebuie sa fie pozitiv.";
    return "";
  };

  const createBotGame = async () => {
    setIsCreating("bot");
    try {
      const validationError = validateSettings();
      if (validationError) {
        setError(validationError);
        setIsCreating("");
        return;
      }
      const newGame = await apiPost("/games/create", { name: "Partida configurata", ...settings, withBots: true });
      router.push(`/game/${newGame.gameId}`);
    } catch (err) {
      setError(err.response?.data?.message || "Nu am putut crea meciul cu boti.");
      setIsCreating("");
    }
  };

  const createMultiplayerLobby = async () => {
    setIsCreating("multi");
    try {
      const validationError = validateSettings();
      if (validationError) {
        setError(validationError);
        setIsCreating("");
        return;
      }
      const newGame = await apiPost("/games", { ownerPlayer: true, name: "Lobby configurat", botCount: 0, ...settings, withBots: false });
      await fetchGames();
      router.push(`/game/${newGame.gameId || newGame.id}`);
    } catch (err) {
      setError(err.response?.data?.message || "Nu am putut crea lobby-ul.");
      setIsCreating("");
    }
  };

  const joinWaitingGame = async (game) => {
    try {
      if (game.status === "WAITING") {
        await apiPost(`/games/${game.gameId}/join`);
      }
      router.push(`/game/${game.gameId}`);
    } catch (err) {
      setError(err.response?.data?.message || "Nu am putut intra in joc.");
    }
  };

  const joinByCode = async (event) => {
    event.preventDefault();
    if (!joinCode.trim()) return;
    try {
      setError("");
      const joinedGame = await apiPost("/games/join-by-code", { code: joinCode });
      router.push(`/game/${joinedGame.gameId}`);
    } catch (err) {
      setError(err.response?.data?.message || "Nu am gasit jocul cu acest cod.");
    }
  };

  const closeGame = async (gameId) => {
    try {
      await apiDelete(`/games/${gameId}`);
      setGames((currentGames) => currentGames.filter((game) => game.gameId !== gameId));
    } catch (err) {
      setError(err.response?.data?.message || "Nu am putut inchide jocul.");
    }
  };

  const handleLogout = () => {
    signOut();
    router.push("/login");
  };

  if (isAuthLoading || !userContext) {
    return <div className="min-h-screen bg-slate-950 text-white flex items-center justify-center">Se verifica sesiunea...</div>;
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <nav className="border-b border-white/10 bg-slate-950/80 px-6 py-4 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.3em] text-red-300">Monopoly Timisoara</p>
            <h1 className="text-2xl font-black">Lobby</h1>
          </div>
          <div className="flex items-center gap-4">
            <span className="hidden rounded-full border border-white/10 bg-white/5 px-4 py-2 text-sm font-semibold sm:block">
              {userContext.username}
            </span>
            <button onClick={handleLogout} className="rounded-full bg-white px-4 py-2 text-sm font-bold text-slate-950 transition hover:bg-red-100">
              Delogare
            </button>
          </div>
        </div>
      </nav>

      <main className="mx-auto max-w-7xl px-6 py-10">
        <section className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="rounded-3xl border border-white/10 bg-white/[0.07] p-8 shadow-2xl">
            <p className="text-sm font-bold uppercase tracking-[0.3em] text-red-100">Configurare joc</p>
            <h2 className="mt-3 max-w-2xl text-4xl font-black tracking-tight">Seteaza partida inainte de start.</h2>
            <div className="mt-6 grid gap-4 md:grid-cols-2">
              <label className="grid gap-2 text-sm font-bold text-slate-200">
                Numar jucatori
                <input
                  type="number"
                  min="2"
                  max="6"
                  value={settings.playerCount}
                  onChange={(event) => updateSetting("playerCount", Number(event.target.value))}
                  className="rounded-2xl bg-white px-4 py-3 text-slate-950"
                />
              </label>
              <label className="grid gap-2 text-sm font-bold text-slate-200">
                Bani initiali
                <input
                  type="number"
                  min="1"
                  value={settings.initialMoney}
                  onChange={(event) => updateSetting("initialMoney", Number(event.target.value))}
                  className="rounded-2xl bg-white px-4 py-3 text-slate-950"
                />
              </label>
              <label className="grid gap-2 text-sm font-bold text-slate-200">
                Runde maxime
                <input
                  type="number"
                  min="1"
                  value={settings.maxRounds}
                  onChange={(event) => updateSetting("maxRounds", Number(event.target.value))}
                  className="rounded-2xl bg-white px-4 py-3 text-slate-950"
                />
              </label>
            </div>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <button
                onClick={createBotGame}
                disabled={Boolean(isCreating)}
                className="rounded-2xl bg-red-500 px-6 py-4 font-black text-white shadow-lg shadow-red-500/25 transition hover:bg-red-400 disabled:opacity-60"
              >
                {isCreating === "bot" ? "Se creeaza..." : "Partida cu boti"}
              </button>
              <button
                onClick={createMultiplayerLobby}
                disabled={Boolean(isCreating)}
                className="rounded-2xl border border-white/20 bg-white/10 px-6 py-4 font-black text-white transition hover:bg-white/20 disabled:opacity-60"
              >
                {isCreating === "multi" ? "Se creeaza..." : "Lobby multiplayer"}
              </button>
            </div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-white/5 p-6">
            <h3 className="text-xl font-black">Intra cu cod</h3>
            <p className="mt-2 text-sm text-slate-300">Scrie codul primit de la prietenul tau.</p>
            <form onSubmit={joinByCode} className="mt-5 grid gap-3">
              <input
                value={joinCode}
                onChange={(event) => setJoinCode(event.target.value.toUpperCase())}
                placeholder="TM-0001"
                className="rounded-2xl border border-white/10 bg-white px-4 py-4 text-lg font-black uppercase tracking-widest text-slate-950 outline-none focus:ring-4 focus:ring-red-500/30"
              />
              <button className="rounded-2xl bg-white px-4 py-4 font-black text-slate-950 transition hover:bg-red-100">
                Intra in joc
              </button>
            </form>
          </div>
        </section>

        <section className="mt-10">
          <div className="mb-5 flex items-end justify-between">
            <div>
              <p className="text-sm font-bold uppercase tracking-[0.25em] text-slate-400">Meciuri</p>
              <h2 className="text-3xl font-black">Jocurile disponibile</h2>
            </div>
            <button onClick={fetchGames} className="rounded-full border border-white/10 px-4 py-2 text-sm font-bold text-slate-200 hover:bg-white/10">
              Refresh
            </button>
          </div>

          {error && <div className="mb-6 rounded-2xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-red-100">{error}</div>}

          {isLoading ? (
            <div className="rounded-3xl border border-white/10 bg-white/5 p-10 text-center text-slate-300">Se incarca meciurile...</div>
          ) : games.length === 0 ? (
            <div className="rounded-3xl border border-dashed border-white/15 bg-white/5 p-10 text-center text-slate-300">
              Nu exista meciuri inca. Creeaza unul si orasul porneste la drum.
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3">
              {games.map((game) => (
                <article key={game.gameId} className="rounded-3xl border border-white/10 bg-white/[0.07] p-6 shadow-xl transition hover:-translate-y-1 hover:bg-white/[0.1]">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="text-sm font-bold text-slate-400">Meci #{game.gameId}</p>
                      <h3 className="mt-1 text-2xl font-black">{game.status === "WAITING" ? "Lobby deschis" : "Partida activa"}</h3>
                    </div>
                    <span className={`rounded-full px-3 py-1 text-xs font-black ${game.status === "ACTIVE" ? "bg-blue-400/15 text-blue-200" : "bg-amber-400/15 text-amber-200"}`}>
                      {game.status}
                    </span>
                  </div>
                  <div className="mt-5 space-y-2 text-sm text-slate-300">
                    <p><span className="font-bold text-white">Cod:</span> <span className="rounded bg-white/10 px-2 py-1 font-black tracking-widest text-white">{game.code}</span></p>
                    <p><span className="font-bold text-white">Jucatori:</span> {game.players?.join(", ") || "-"}</p>
                    <p><span className="font-bold text-white">Rand:</span> {game.turn || "-"}</p>
                  </div>
                  <div className="mt-6 grid grid-cols-[1fr_auto] gap-2">
                    <button
                      onClick={() => joinWaitingGame(game)}
                      className="rounded-2xl bg-white px-4 py-3 font-black text-slate-950 transition hover:bg-red-100"
                    >
                      {game.status === "WAITING" ? "Intra in lobby" : "Continua jocul"}
                    </button>
                    <button
                      onClick={() => closeGame(game.gameId)}
                      className="rounded-2xl border border-red-300/30 px-4 py-3 font-black text-red-100 transition hover:bg-red-500/20"
                    >
                      Inchide
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
