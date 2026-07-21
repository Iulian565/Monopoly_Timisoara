"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";
import { useParams, useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { useGame } from "@/context/GameContext";
import { cellsData, getGridPosition } from "@/data/boardData";

const groupColors = {
  brown: "#8b5a2b",
  sky: "#38bdf8",
  pink: "#ec4899",
  orange: "#f97316",
  red: "#ef4444",
  yellow: "#eab308",
  green: "#22c55e",
  blue: "#2563eb",
};

const tileIcons = {
  start: "GO",
  chance: "?",
  event: "?",
  tax: "$",
  transport: "~",
  skip: "~",
  skip_turn: "!",
  special: "!",
};

const diceDots = {
  1: [4],
  2: [0, 8],
  3: [0, 4, 8],
  4: [0, 2, 6, 8],
  5: [0, 2, 4, 6, 8],
  6: [0, 2, 3, 5, 6, 8],
};

function Dice({ value, rolling = false, className = "" }) {
  const dots = diceDots[value] || [];
  return (
    <div className={`dice-face grid grid-cols-3 grid-rows-3 gap-1 rounded-xl border border-white/70 bg-white p-2 shadow-2xl shadow-slate-950/20 ring-4 ring-slate-950/10 transition-transform sm:rounded-2xl sm:p-3 ${className || "h-12 w-12 sm:h-16 sm:w-16"} ${rolling ? "rotate-6 scale-110" : ""}`}>
      {Array.from({ length: 9 }).map((_, index) => (
        <span key={index} className={`rounded-full ${dots.includes(index) ? "bg-slate-950" : "bg-transparent"}`} />
      ))}
    </div>
  );
}

function DiceRollOverlay({ visible, rolling, dice, animationKey }) {
  if (!visible) return null;

  return (
    <div className={`dice-roll-layer ${rolling ? "is-rolling" : "is-settled"}`} aria-hidden="true">
      {dice.map((die, index) => (
        <div key={`${animationKey}-${index}`} className={`dice-roll-track dice-roll-track-${index + 1}`}>
          <Dice value={die} rolling={rolling} className="h-14 w-14 sm:h-20 sm:w-20 lg:h-24 lg:w-24" />
        </div>
      ))}
    </div>
  );
}

function cardTone(type) {
  if (type === "reward") return "border-emerald-200 bg-emerald-50 text-emerald-900";
  if (type === "tax") return "border-red-200 bg-red-50 text-red-900";
  if (type === "double_next_roll") return "border-blue-200 bg-blue-50 text-blue-900";
  return "border-amber-200 bg-amber-50 text-amber-900";
}

function cardBadge(type) {
  if (type === "reward") return "Bani";
  if (type === "tax") return "Taxa";
  if (type === "double_next_roll") return "Zar x2";
  return "2 carti";
}

function EventCard({ card, compact = false }) {
  return (
    <div className={`rounded-2xl border px-3 py-2 shadow-sm ${cardTone(card.type)}`}>
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className={`font-black leading-tight ${compact ? "text-sm" : "text-base"}`}>{card.title}</p>
          <p className="mt-1 text-xs font-semibold opacity-80">{card.description}</p>
        </div>
        <span className="shrink-0 rounded-full bg-white/70 px-2 py-1 text-[10px] font-black uppercase tracking-wide">
          {cardBadge(card.type)}
        </span>
      </div>
    </div>
  );
}

function actionKind(description = "") {
  const text = description.toLowerCase();
  if (text.includes("chirie")) return "rent";
  if (text.includes("taxa") || text.includes("plateste")) return "tax";
  if (text.includes("cumparat")) return "buy";
  if (text.includes("eveniment local")) return "event";
  if (text.includes("zar") || text.includes("a dat")) return "roll";
  return "move";
}

function actionStyle(kind) {
  if (kind === "rent") return "border-sky-200 bg-sky-50 text-sky-900";
  if (kind === "tax") return "border-rose-200 bg-rose-50 text-rose-900";
  if (kind === "buy") return "border-emerald-200 bg-emerald-50 text-emerald-900";
  if (kind === "event") return "border-amber-200 bg-amber-50 text-amber-900";
  if (kind === "roll") return "border-indigo-200 bg-indigo-50 text-indigo-900";
  return "border-slate-200 bg-slate-50 text-slate-800";
}

function actionLabel(kind) {
  if (kind === "rent") return "Chirie";
  if (kind === "tax") return "Taxa";
  if (kind === "buy") return "Cumparare";
  if (kind === "event") return "Eveniment";
  if (kind === "roll") return "Zar";
  return "Mutare";
}

function actionText(description = "", playerName = "") {
  if (description.includes("si-a jucat tura:")) {
    return "si-a incheiat tura.";
  }
  const prefix = `${playerName} `;
  if (playerName && description.startsWith(prefix)) {
    return description.slice(prefix.length);
  }
  return description;
}

function normalizeTile(tile) {
  const fallback = cellsData[tile.position] || {};
  const property = tile.property;
  const uiType = property ? "property" : tile.type === "event" ? "chance" : tile.type === "skip" ? "transport" : tile.type;
  return {
    id: tile.position,
    position: tile.position,
    propertyId: property?.id,
    name: tile.name,
    type: uiType,
    color: property ? groupColors[property.colorGroup] : null,
    price: property?.price,
    description: fallback.description || tile.effect || tile.type,
    icon: tileIcons[tile.type] || tileIcons[uiType] || "•",
  };
}

export default function GameRoomPage() {
  const params = useParams();
  const router = useRouter();
  const gameId = params.gameId;

  const { userContext } = useAuth();
  const {
    joinGame,
    gameState,
    lastMessage,
    rollDice,
    buyProperty,
    upgradeProperty,
    endTurn,
    startGame,
    leaveGame,
    closeGame,
    transferProperty,
    runDemoScenario,
    isConnected,
    isRealtimeConnected,
    isActionLoading,
    isRolling,
    error,
  } = useGame();

  const [selectedCell, setSelectedCell] = useState(null);
  const [isManualSelection, setIsManualSelection] = useState(false);
  const [manualSelectionPosition, setManualSelectionPosition] = useState(null);
  const [animatedDice, setAnimatedDice] = useState([1, 1]);
  const [isDiceOverlayVisible, setIsDiceOverlayVisible] = useState(false);
  const [rollAnimationKey, setRollAnimationKey] = useState(0);
  const [demoMessage, setDemoMessage] = useState("");
  const diceHideTimerRef = useRef(null);

  useEffect(() => {
    if (gameId) joinGame(gameId);
  }, [gameId, joinGame]);

  const players = gameState?.players?.length > 0 ? gameState.players : [];
  const currentTurn = gameState?.currentPlayerTurn || players[0]?.username;
  const me = players.find((player) => player.userId === userContext?.userId || player.username === userContext?.username);
  const myPosition = me?.position;
  const isMyTurn = gameState?.gameStatus === "ACTIVE" && currentTurn === me?.username;
  const tiles = gameState?.tiles?.length ? gameState.tiles.map(normalizeTile) : cellsData;
  const currentPlayerTile = me ? tiles.find((tile) => (tile.position ?? tile.id) === myPosition) : null;
  const shouldUseManualSelection = isManualSelection && selectedCell && manualSelectionPosition === myPosition;
  const activeCell = shouldUseManualSelection ? selectedCell : currentPlayerTile;
  const ownedByPosition = new Map();
  for (const property of gameState?.properties || []) {
    ownedByPosition.set(property.position, property);
  }
  const selectedOwned = activeCell ? ownedByPosition.get(activeCell.position ?? activeCell.id) : null;
  const selectedOwner = selectedOwned ? players.find((player) => player.playerId === selectedOwned.ownerPlayerId) : null;
  const canBuySelected = Boolean(
    activeCell?.type === "property" && isMyTurn && !isActionLoading && !selectedOwned && me?.position === (activeCell.position ?? activeCell.id),
  );
  const canUpgradeSelected = Boolean(
    selectedOwned
      && selectedOwned.ownerPlayerId === me?.playerId
      && selectedOwned.level < 3
      && isMyTurn
      && !isActionLoading
      && me?.position === (activeCell?.position ?? activeCell?.id),
  );
  const transferTarget = selectedOwned
    ? players.find((player) => player.playerId !== selectedOwned.ownerPlayerId)
    : null;
  const canTransferSelected = Boolean(
    selectedOwned
      && transferTarget
      && selectedOwned.ownerPlayerId === me?.playerId
      && isMyTurn
      && !isActionLoading
      && me?.position === (activeCell?.position ?? activeCell?.id),
  );
  const displayDice = isRolling ? animatedDice : gameState?.diceResults || [1, 1];
  const eventCards = gameState?.eventCards || [];
  const latestEvent = gameState?.latestEvent;
  const latestEventCards = latestEvent?.cards || gameState?.latestEventCards || [];
  const recentActions = gameState?.recentActions || [];
  const leaderboard = gameState?.leaderboard || [];
  const isFinished = gameState?.gameStatus === "FINISHED";
  const winnerPlayer = players.find((player) => player.playerId === gameState?.winnerPlayerId);
  const winnerName = gameState?.winnerName || winnerPlayer?.username || leaderboard[0]?.name;

  useEffect(() => {
    if (!isRolling) return undefined;
    const interval = window.setInterval(() => {
      setAnimatedDice([
        Math.floor(Math.random() * 6) + 1,
        Math.floor(Math.random() * 6) + 1,
      ]);
    }, 90);
    return () => window.clearInterval(interval);
  }, [isRolling]);

  useEffect(() => {
    if (isRolling || !isDiceOverlayVisible) return undefined;
    diceHideTimerRef.current = window.setTimeout(() => {
      setIsDiceOverlayVisible(false);
    }, 900);
    return () => window.clearTimeout(diceHideTimerRef.current);
  }, [isDiceOverlayVisible, isRolling]);

  const handleRollDice = () => {
    window.clearTimeout(diceHideTimerRef.current);
    setAnimatedDice([
      Math.floor(Math.random() * 6) + 1,
      Math.floor(Math.random() * 6) + 1,
    ]);
    setIsDiceOverlayVisible(true);
    setRollAnimationKey((current) => current + 1);
    rollDice(gameId);
  };

  const handleLeave = async () => {
    await leaveGame(gameId);
    router.push("/dashboard");
  };

  const handleCloseGame = async () => {
    await closeGame(gameId);
    router.push("/dashboard");
  };

  const handleRunDemo = async () => {
    const result = await runDemoScenario();
    if (result?.gameId) {
      setDemoMessage(`Demo OK: proprietatea ${result.propertyId} a fost transferata.`);
      router.push(`/game/${result.gameId}`);
    }
  };

  if (!isConnected) {
    return (
      <div className="flex h-screen items-center justify-center bg-slate-950 text-xl font-bold text-white">
        Se conecteaza la camera #{gameId}...
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,#1f2937,#0f172a_48%,#020617)] p-3 text-white lg:p-4 xl:h-screen xl:overflow-hidden">
      <div className="mx-auto grid h-full max-w-[1500px] gap-4 xl:min-h-0 xl:grid-cols-[minmax(620px,1fr)_380px] xl:items-stretch 2xl:grid-cols-[minmax(680px,1fr)_400px]">
        <section className="flex min-h-0 flex-col rounded-[1.5rem] border border-white/10 bg-white/[0.06] p-3 shadow-2xl backdrop-blur lg:p-4">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.28em] text-red-200">Cod {gameState?.code || `TM-${String(gameId).padStart(4, "0")}`}</p>
              <h1 className="text-2xl font-black lg:text-3xl">Monopoly Timisoara</h1>
            </div>
            <div className="flex flex-wrap justify-end gap-2">
              <span className="rounded-full bg-white/10 px-3 py-1.5 text-xs font-bold lg:px-4 lg:py-2 lg:text-sm">
                Runda {gameState?.round || 0}/{gameState?.maxRounds || 25}
              </span>
              <span className="rounded-full bg-red-500/20 px-3 py-1.5 text-xs font-bold text-red-100 lg:px-4 lg:py-2 lg:text-sm">
                {isFinished && winnerName ? `Castigator: ${winnerName}` : gameState?.gameStatus}
              </span>
              <span className={`rounded-full px-3 py-1.5 text-xs font-bold lg:px-4 lg:py-2 lg:text-sm ${isRealtimeConnected ? "bg-emerald-500/20 text-emerald-100" : "bg-amber-500/20 text-amber-100"}`}>
                {isRealtimeConnected ? "Live" : "Local"}
              </span>
            </div>
          </div>

          <div className="mx-auto aspect-square w-full rounded-[1.5rem] border border-white/30 bg-[linear-gradient(135deg,#dbeafe,#ccfbf1_45%,#fee2e2)] p-3 shadow-2xl shadow-black/30 lg:p-4" style={{ maxWidth: "min(74vh, 780px)" }}>
            <div className="relative grid h-full w-full grid-cols-11 grid-rows-11 gap-[3px] overflow-hidden rounded-[1.25rem]">
              {tiles.map((cell, index) => {
                const pos = getGridPosition(cell.position ?? index);
                const playersOnCell = players.filter((player) => player.position === (cell.position ?? index));
                const owned = ownedByPosition.get(cell.position ?? index);
                const owner = owned ? players.find((player) => player.playerId === owned.ownerPlayerId) : null;
                const houseCount = owned ? Math.max(0, Math.min(3, owned.level || 0)) : 0;

                return (
                  <button
                    key={cell.id}
                    type="button"
                    onClick={() => {
                      setSelectedCell(cell);
                      setIsManualSelection(true);
                      setManualSelectionPosition(myPosition);
                    }}
                    className={`relative flex min-h-0 flex-col overflow-hidden rounded-xl border border-white/70 bg-white/90 text-center text-[10px] text-slate-950 shadow-sm ring-1 ring-slate-950/10 transition hover:z-10 hover:scale-105 hover:shadow-xl ${
                      activeCell?.id === cell.id ? "outline outline-4 outline-red-500/60" : ""
                    }`}
                    style={{ gridRow: pos.row, gridColumn: pos.col }}
                  >
                    {cell.type === "property" && cell.color ? (
                      <span className="h-5 w-full border-b border-white/70" style={{ backgroundColor: cell.color }} />
                    ) : (
                      <span className="flex h-5 w-full items-center justify-center bg-slate-950 text-[9px] font-black text-white">{cell.icon}</span>
                    )}
                    <span className="flex flex-1 items-center justify-center px-1 font-black leading-tight">{cell.name}</span>
                    {cell.price && <span className="pb-1 text-[9px] font-bold text-slate-500">{cell.price} lei</span>}
                    {owned && (
                      <span className="absolute right-1 top-1 flex max-w-[70%] items-center gap-0.5 rounded-full bg-emerald-700 px-1.5 py-0.5 text-[8px] font-black text-white shadow">
                        {Array.from({ length: houseCount }).map((_, houseIndex) => (
                          <span key={houseIndex} className="h-1.5 w-1.5 rounded-[1px] bg-lime-300" />
                        ))}
                        <span className="truncate">{owner?.username || owned.ownerName || "cumparat"}</span>
                      </span>
                    )}
                    {playersOnCell.length > 0 && (
                      <span className="absolute bottom-1 left-1/2 flex -translate-x-1/2 gap-1 rounded-full bg-slate-950/15 px-1 py-0.5">
                        {playersOnCell.map((player) => (
                          <span
                            key={player.playerId}
                            title={player.username}
                            className="h-3.5 w-3.5 rounded-full border-2 border-slate-950 shadow"
                            style={{ backgroundColor: player.color || "#f97316" }}
                          />
                        ))}
                      </span>
                    )}
                  </button>
                );
              })}

              <div className="relative col-start-2 col-end-11 row-start-2 row-end-11 flex flex-col items-center justify-center overflow-hidden rounded-[2rem] border border-white/30 bg-white/35 px-2 text-center shadow-inner backdrop-blur">
                <Image
                  src="/assets/timisoara-cathedral-transparent.png"
                  alt=""
                  aria-hidden="true"
                  width={520}
                  height={520}
                  unoptimized
                  onError={(event) => {
                    event.currentTarget.style.display = "none";
                  }}
                  className="pointer-events-none absolute inset-1/2 h-[82%] w-[82%] -translate-x-1/2 -translate-y-1/2 object-contain opacity-20 mix-blend-multiply"
                />
                <div className="relative z-10 flex flex-col items-center justify-center">
                  <p className="text-xs font-black uppercase text-red-700 sm:text-sm">Timisoara Edition</p>
                  <h2 className="mt-1 -rotate-3 text-3xl font-black uppercase text-red-600 sm:text-5xl md:text-6xl">Monopoly</h2>
                  <div className={`mt-4 flex gap-3 transition-opacity sm:mt-8 sm:gap-4 ${isDiceOverlayVisible ? "opacity-35" : "opacity-100"}`}>
                    {displayDice.map((die, index) => (
                      <Dice key={index} value={die} rolling={isRolling} />
                    ))}
                  </div>
                  {currentPlayerTile && (
                    <div className="mt-3 max-w-[85%] rounded-2xl bg-white/70 px-4 py-2 text-slate-950 shadow-sm sm:mt-4 sm:px-5 sm:py-3">
                      <p className="text-[9px] font-black uppercase tracking-[0.18em] text-slate-500 sm:text-[10px] sm:tracking-[0.22em]">Casuta ta</p>
                      <p className="text-sm font-black leading-tight sm:text-lg" style={{ color: currentPlayerTile.color || "#0f172a" }}>
                        {currentPlayerTile.name}
                      </p>
                    </div>
                  )}
                  {isFinished && winnerName && (
                    <div className="mt-3 max-w-[88%] rounded-2xl bg-emerald-600 px-4 py-2 text-white shadow-lg sm:mt-4 sm:px-5 sm:py-3">
                      <p className="text-[9px] font-black uppercase tracking-[0.18em] text-emerald-100 sm:text-[10px]">Castigator</p>
                      <p className="text-lg font-black leading-tight sm:text-2xl">{winnerName}</p>
                    </div>
                  )}
                  <p className="mt-3 max-w-[90%] rounded-2xl bg-slate-950/10 px-3 py-2 text-xs font-bold text-slate-800 sm:mt-4 sm:max-w-sm sm:rounded-full sm:px-4 sm:text-sm">
                    {lastMessage || "Arunca zarurile si cucereste orasul."}
                  </p>
                </div>
              </div>
              <DiceRollOverlay
                visible={isDiceOverlayVisible}
                rolling={isRolling}
                dice={isRolling ? animatedDice : displayDice}
                animationKey={rollAnimationKey}
              />
            </div>
          </div>
        </section>

        <aside className="flex min-h-0 flex-col overflow-hidden rounded-[1.5rem] border border-white/10 bg-white text-slate-950 shadow-2xl xl:h-full">
          <div className="bg-slate-950 p-4 text-white">
            <div className="flex items-center justify-between gap-3">
              <div className="min-w-0">
                <p className="text-xs font-bold uppercase tracking-[0.25em] text-slate-400">{isFinished ? "Castigator" : "Rand curent"}</p>
                <h2 className="truncate text-xl font-black">{isFinished ? winnerName || "Joc incheiat" : currentTurn || "Asteptare"}</h2>
              </div>
              <div className="flex shrink-0 gap-2">
                <button
                  onClick={handleCloseGame}
                  disabled={isActionLoading}
                  className="rounded-full border border-red-300/40 bg-red-500/15 px-3 py-2 text-xs font-bold text-red-100 hover:bg-red-500/25 disabled:opacity-60"
                >
                  Inchide
                </button>
                <button onClick={handleLeave} className="rounded-full bg-white/10 px-3 py-2 text-xs font-bold hover:bg-white/20">
                  Iesi
                </button>
              </div>
            </div>
            <div className={`mt-3 rounded-2xl px-4 py-2.5 text-sm font-black ${isFinished ? "bg-amber-400 text-slate-950" : isMyTurn ? "bg-emerald-500 text-white" : "bg-white/10 text-slate-200"}`}>
              {isFinished ? `Castiga ${winnerName || "jucatorul cu cea mai mare avere"}` : gameState?.gameStatus === "WAITING" ? "Lobby in asteptare" : isMyTurn ? "E randul tau" : `Asteapta ${currentTurn || "-"}`}
            </div>
            <button
              onClick={handleRunDemo}
              disabled={isActionLoading}
              className="mt-3 w-full rounded-2xl bg-white/10 px-4 py-2 text-sm font-black text-white hover:bg-white/20 disabled:opacity-60"
            >
              Ruleaza demo API
            </button>
            {demoMessage && <p className="mt-2 text-xs font-bold text-emerald-200">{demoMessage}</p>}
          </div>

          <div className="grid gap-2 border-b border-slate-200 p-3">
            {gameState?.gameStatus === "WAITING" ? (
              <button
                onClick={() => startGame(gameId)}
                disabled={players.length < 2 || isActionLoading}
                className="rounded-2xl bg-emerald-600 px-4 py-3 font-black text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-slate-300"
              >
                {players.length < 2 ? "Mai trebuie un jucator" : "Porneste jocul"}
              </button>
            ) : (
              <>
                <button
                  onClick={handleRollDice}
                  disabled={!isMyTurn || isActionLoading || me?.hasRolled || gameState?.gameStatus === "FINISHED"}
                  className="rounded-2xl bg-blue-600 px-4 py-3 font-black text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                >
                  Arunca zarurile
                </button>
                <button
                  onClick={() => endTurn(gameId)}
                  disabled={!isMyTurn || isActionLoading || !me?.hasRolled || gameState?.gameStatus === "FINISHED"}
                  className="rounded-2xl bg-red-600 px-4 py-3 font-black text-white transition hover:bg-red-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                >
                  {me?.hasRolled ? "Preda randul" : "Arunca mai intai"}
                </button>
              </>
            )}
          </div>

          <div className="max-h-52 overflow-y-auto border-b border-slate-200 p-3">
            <h3 className="mb-2 text-xs font-black uppercase tracking-[0.2em] text-slate-500">Jucatori</h3>
            <div className="space-y-2">
              {players.map((player) => (
                <div key={player.playerId} className={`rounded-2xl border px-3 py-2 ${player.username === currentTurn ? "border-emerald-400 bg-emerald-50" : "border-slate-200 bg-slate-50"}`}>
                  <div className="flex items-center justify-between gap-3">
                    <div className="flex min-w-0 items-center gap-2">
                      <span className="h-4 w-4 rounded-full border border-slate-950" style={{ backgroundColor: player.color || "#f97316" }} />
                      <span className="truncate font-black">{player.username}</span>
                      {player.isBot && <span className="rounded-full bg-slate-200 px-2 py-0.5 text-[10px] font-black text-slate-600">BOT</span>}
                      {player.pendingDoubleRoll && <span className="rounded-full bg-blue-100 px-2 py-0.5 text-[10px] font-black text-blue-700">x2</span>}
                    </div>
                    <span className="font-black text-emerald-700">{player.money} lei</span>
                  </div>
                  <p className="mt-1 text-xs font-semibold text-slate-500">
                    Pozitie {player.position}{player.skippedTurns ? ` - sta ${player.skippedTurns} tura` : ""}{player.bankrupt ? " - faliment" : ""}
                  </p>
                </div>
              ))}
            </div>
          </div>

          {recentActions.length > 0 && (
            <div className="max-h-40 overflow-y-auto border-b border-slate-200 bg-white p-3">
              <div className="mb-2 flex items-center justify-between gap-3">
                <h3 className="text-xs font-black uppercase tracking-[0.2em] text-slate-500">Activitate</h3>
                <span className="rounded-full bg-slate-100 px-3 py-1 text-[10px] font-black uppercase tracking-wide text-slate-500">
                  Live
                </span>
              </div>
              <div className="space-y-2">
                {recentActions.slice(0, 5).map((action) => {
                  const kind = actionKind(action.description);
                  return (
                    <div key={action.id} className={`rounded-2xl border px-3 py-2 shadow-sm ${actionStyle(kind)}`}>
                      <div className="flex items-start justify-between gap-3">
                        <div className="min-w-0">
                          <p className="truncate text-xs font-black text-slate-950">{action.playerName || "Jucator"}</p>
                          <p className="mt-1 text-xs font-semibold leading-5 opacity-80">
                            {actionText(action.description, action.playerName)}
                          </p>
                        </div>
                        <span className="shrink-0 rounded-full bg-white/80 px-2 py-1 text-[10px] font-black uppercase tracking-wide">
                          {actionLabel(kind)}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          <div className="min-h-0 flex-1 overflow-y-auto bg-slate-50 p-3">
            {isFinished && (
              <div className="mb-3 rounded-3xl border border-emerald-200 bg-white p-3 shadow-sm">
                <p className="text-[10px] font-black uppercase tracking-[0.18em] text-emerald-700">Clasament final</p>
                <h3 className="mt-1 text-xl font-black text-slate-950">
                  {winnerName ? `${winnerName} castiga jocul` : "Joc incheiat"}
                </h3>
                <div className="mt-3 space-y-2">
                  {leaderboard.slice(0, 4).map((entry, index) => (
                    <div key={entry.playerId} className={`flex items-center justify-between gap-3 rounded-2xl px-3 py-2 text-sm font-bold ${index === 0 ? "bg-emerald-50 text-emerald-900" : "bg-slate-100 text-slate-700"}`}>
                      <span className="min-w-0 truncate">{index + 1}. {entry.name}</span>
                      <span className="shrink-0 font-black">{entry.totalValue} lei</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {latestEvent && latestEventCards.length > 0 && (
              <div className="mb-4 rounded-3xl border border-amber-200 bg-white p-3 shadow-sm">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-[10px] font-black uppercase tracking-[0.18em] text-amber-700">Eveniment local tras</p>
                    <p className="text-sm font-black text-slate-900">{latestEvent.playerName || "Jucator"}</p>
                  </div>
                  <span className="rounded-full bg-amber-100 px-3 py-1 text-[10px] font-black uppercase tracking-wide text-amber-800">
                    Aplicat
                  </span>
                </div>
                <div className="mt-2 grid gap-2">
                  {latestEventCards.map((card, cardIndex) => (
                    <EventCard key={`${latestEvent.description}-${card.id}-${cardIndex}`} card={card} />
                  ))}
                </div>
              </div>
            )}
            {activeCell ? (
              <div>
                {isManualSelection && currentPlayerTile && activeCell.id !== currentPlayerTile.id && (
                  <button
                    onClick={() => setIsManualSelection(false)}
                    className="mb-3 rounded-full bg-slate-200 px-3 py-1 text-xs font-black text-slate-700 hover:bg-slate-300"
                  >
                    Revino la casuta ta
                  </button>
                )}
                <h4 className="text-2xl font-black" style={{ color: activeCell.color || "#0f172a" }}>{activeCell.name}</h4>
                <p className="mt-1 text-xs font-black uppercase tracking-[0.2em] text-slate-400">{activeCell.type}</p>
                <p className="mt-3 text-sm leading-6 text-slate-600">{activeCell.description}</p>
                {activeCell.type === "chance" && (
                  <div className="mt-4 rounded-3xl border border-amber-200 bg-amber-50 p-3">
                    <div className="flex items-center justify-between gap-3">
                      <p className="text-sm font-black text-amber-900">Pachet eveniment local</p>
                      <span className="rounded-full bg-white px-3 py-1 text-[10px] font-black uppercase tracking-wide text-amber-700">
                        Automat
                      </span>
                    </div>
                    <div className="mt-3 grid gap-2">
                      {eventCards.map((card) => (
                        <EventCard key={card.id} card={card} compact />
                      ))}
                    </div>
                  </div>
                )}
                {(activeCell.type === "skip_turn" || activeCell.name?.toLowerCase().includes("penitenciar")) && (
                  <div className="mt-4 rounded-2xl bg-red-100 p-3 text-sm font-bold text-red-800">
                    Cand pici aici, stai o tura.
                  </div>
                )}
                {activeCell.price && <p className="mt-3 text-lg font-black text-emerald-700">{activeCell.price} lei</p>}
                {selectedOwned && (
                  <div className="mt-4 rounded-2xl bg-slate-100 p-3 text-sm font-bold text-slate-700">
                    Detinuta de {selectedOwner?.username || "alt jucator"} · upgrade {selectedOwned.level}
                  </div>
                )}
                {canTransferSelected && (
                  <button
                    onClick={() => transferProperty(gameId, selectedOwned.propertyId, selectedOwned.ownerPlayerId, transferTarget.playerId)}
                    disabled={isActionLoading}
                    className="mt-3 w-full rounded-2xl bg-indigo-600 px-4 py-3 font-black text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                  >
                    Transfera catre {transferTarget.username}
                  </button>
                )}
                {activeCell.type === "property" && (
                  <button
                    onClick={() => buyProperty(activeCell.position ?? activeCell.id, gameId)}
                    disabled={!canBuySelected}
                    className="mt-4 w-full rounded-2xl bg-emerald-600 px-4 py-3 font-black text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                  >
                    {selectedOwned ? "Deja cumparata" : me?.position !== (activeCell.position ?? activeCell.id) ? "Trebuie sa ajungi aici" : "Cumpara proprietatea"}
                  </button>
                )}
                {selectedOwned?.ownerPlayerId === me?.playerId && (
                  <button
                    onClick={() => upgradeProperty(selectedOwned.propertyId, gameId)}
                    disabled={!canUpgradeSelected}
                    className="mt-3 w-full rounded-2xl bg-lime-600 px-4 py-3 font-black text-white transition hover:bg-lime-700 disabled:cursor-not-allowed disabled:bg-slate-300"
                  >
                    {selectedOwned.level >= 3 ? "Upgrade maxim" : me?.position !== (activeCell.position ?? activeCell.id) ? "Revino pe proprietate" : "Construieste upgrade"}
                  </button>
                )}
              </div>
            ) : (
              <div className="flex h-full items-center justify-center rounded-2xl border border-dashed border-slate-300 p-6 text-center text-sm font-semibold text-slate-400">
                Selecteaza o casuta pentru detalii si actiuni.
              </div>
            )}
          </div>

          {(lastMessage || error) && (
            <div className={`border-t p-3 text-center text-sm font-bold ${error ? "border-red-200 bg-red-50 text-red-700" : "border-amber-200 bg-amber-50 text-amber-800"}`}>
              {error || lastMessage}
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
