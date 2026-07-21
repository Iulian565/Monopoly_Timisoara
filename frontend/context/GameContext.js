"use client";

import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { apiDelete, apiGet, apiPatch, apiPost } from "@/services/apiService";
import { connectGameWS } from "@/services/ws-connect";

const GameContext = createContext(null);

const initialGameState = {
  players: [],
  properties: [],
  tiles: [],
  currentPlayerTurn: null,
  diceResults: [1, 1],
  gameStatus: "LOBBY",
};

export function useGame() {
  return useContext(GameContext);
}

export function GameProvider({ children }) {
  const [gameState, setGameState] = useState(initialGameState);
  const [lastMessage, setLastMessage] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isRealtimeConnected, setIsRealtimeConnected] = useState(false);
  const [isActionLoading, setIsActionLoading] = useState(false);
  const [isRolling, setIsRolling] = useState(false);
  const [error, setError] = useState("");
  const socketRef = useRef(null);
  const currentGameIdRef = useRef(null);

  const loadGameState = useCallback(async (gameId, fallbackMessage = null) => {
    const [state] = await Promise.all([
      apiGet(`/games/${gameId}/state`),
      apiGet("/board/tiles").catch(() => null),
      apiGet("/properties").catch(() => null),
      apiGet(`/games/${gameId}/players`).catch(() => null),
    ]);
    setGameState(state);
    setLastMessage(fallbackMessage || state.lastEvent || null);
    setIsConnected(true);
    return state;
  }, []);

  const connectRealtime = useCallback((gameId) => {
    socketRef.current?.close();
    currentGameIdRef.current = gameId;
    setIsRealtimeConnected(false);
    socketRef.current = connectGameWS({
      gameId,
      onOpen: () => setIsRealtimeConnected(true),
      onClose: () => setIsRealtimeConnected(false),
      onMessage: (message) => {
        if (message?.type === "game_deleted") {
          setLastMessage("Jocul a fost sters.");
          return;
        }
        if (message?.type === "game_updated" || message?.payload?.type === "game_updated") {
          loadGameState(gameId).catch(() => setError("Nu am putut sincroniza jocul."));
        }
      },
    });
  }, [loadGameState]);

  const joinGame = useCallback(async (gameId) => {
    setIsConnected(false);
    setError("");
    try {
      await loadGameState(gameId);
      connectRealtime(gameId);
    } catch (err) {
      setError(err.response?.data?.message || "Nu am putut incarca jocul.");
    }
  }, [connectRealtime, loadGameState]);

  useEffect(() => () => socketRef.current?.close(), []);

  const runAction = async (action, fallbackError) => {
    setIsActionLoading(true);
    setError("");
    try {
      const message = await action();
      return message;
    } catch (err) {
      const message = err.response?.data?.message || fallbackError;
      setError(message);
      setLastMessage(message);
      return null;
    } finally {
      setIsActionLoading(false);
    }
  };

  const rollDice = async (gameId) => {
    await runAction(async () => {
      setIsRolling(true);
      const [result] = await Promise.all([
        apiPost(`/games/${gameId}/roll-dice`),
        new Promise((resolve) => window.setTimeout(resolve, 850)),
      ]);
      await loadGameState(gameId, result.message);
      setIsRolling(false);
      return result.message;
    }, "Nu am putut arunca zarurile.");
    setIsRolling(false);
  };

  const buyProperty = async (tilePosition, gameId) => {
    await runAction(async () => {
      await apiPost(`/games/${gameId}/buy-property`, { tilePosition });
      await loadGameState(gameId, "Proprietatea a fost cumparata.");
    }, "Nu am putut cumpara proprietatea.");
  };

  const upgradeProperty = async (propertyId, gameId) => {
    await runAction(async () => {
      await apiPost(`/games/${gameId}/properties/${propertyId}/upgrade`);
      await loadGameState(gameId, "Upgrade construit.");
    }, "Nu am putut construi upgrade-ul.");
  };

  const transferProperty = async (gameId, propertyId, fromPlayerId, toPlayerId) => {
    await runAction(async () => {
      await apiPost(`/games/${gameId}/properties/${propertyId}/transfer`, { fromPlayerId, toPlayerId });
      await loadGameState(gameId, "Proprietatea a fost transferata.");
    }, "Nu am putut transfera proprietatea.");
  };

  const endTurn = async (gameId) => {
    await runAction(async () => {
      await apiPost(`/games/${gameId}/end-turn`);
      await loadGameState(gameId);
    }, "Nu am putut finaliza tura.");
  };

  const startGame = async (gameId) => {
    await runAction(async () => {
      await apiPost(`/games/${gameId}/start`);
      await loadGameState(gameId, "Jocul a inceput.");
    }, "Nu am putut porni jocul.");
  };

  const saveGameSettings = async (gameId, settings) => {
    await runAction(async () => {
      await apiPatch(`/games/${gameId}/settings`, settings);
      await loadGameState(gameId, "Setarile au fost salvate.");
    }, "Nu am putut salva setarile.");
  };

  const runDemoScenario = async () => {
    return runAction(async () => {
      const demo = await apiPost("/games/demo/reset");
      await apiGet(`/game-settings/games/${demo.gameId}`);
      await apiGet("/board/tiles");
      await apiGet("/properties");
      await apiGet(`/games/${demo.gameId}/players`);
      await apiPost(`/games/${demo.gameId}/properties/${demo.propertyId}/purchase`, { playerId: demo.player1Id });
      await apiGet(`/games/${demo.gameId}/players/${demo.player1Id}/properties`);
      await apiPost(`/games/${demo.gameId}/properties/${demo.propertyId}/transfer`, {
        fromPlayerId: demo.player1Id,
        toPlayerId: demo.player2Id,
      });
      await apiGet(`/games/${demo.gameId}/players/${demo.player2Id}/properties`);
      const state = await loadGameState(demo.gameId, "Scenariul demo a rulat complet.");
      return { ...demo, state };
    }, "Nu am putut rula scenariul demo.");
  };

  const leaveGame = async (gameId) => {
    await runAction(async () => {
      await apiPost(`/games/${gameId}/leave`);
    }, "Nu am putut parasi jocul.");
  };

  const closeGame = async (gameId) => {
    await runAction(async () => {
      await apiDelete(`/games/${gameId}`);
    }, "Nu am putut inchide jocul.");
  };

  return (
    <GameContext.Provider
      value={{
        gameState,
        lastMessage,
        joinGame,
        rollDice,
        buyProperty,
        transferProperty,
        upgradeProperty,
        endTurn,
        startGame,
        saveGameSettings,
        runDemoScenario,
        leaveGame,
        closeGame,
        isConnected,
        isRealtimeConnected,
        isActionLoading,
        isRolling,
        error,
      }}
    >
      {children}
    </GameContext.Provider>
  );
}
