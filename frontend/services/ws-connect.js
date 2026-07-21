export function connectGameWS({ gameId, onMessage, onOpen, onClose }) {
  if (!gameId || typeof window === "undefined") return null;

  const configuredUrl = process.env.NEXT_PUBLIC_WS_URL || "/api/ws";
  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const wsBaseUrl = configuredUrl.startsWith("ws")
    ? configuredUrl
    : `${protocol}//${window.location.host}${configuredUrl}`;

  const socket = new WebSocket(`${wsBaseUrl}/games/${gameId}`);

  socket.onopen = () => {
    onOpen?.();
    socket.send(JSON.stringify({ type: "client_ready", gameId }));
  };

  socket.onmessage = (event) => {
    try {
      onMessage?.(JSON.parse(event.data));
    } catch {
      onMessage?.({ type: "message", payload: event.data });
    }
  };

  socket.onclose = () => {
    onClose?.();
  };

  return socket;
}
