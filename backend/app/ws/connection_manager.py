from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, game_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.setdefault(game_id, []).append(websocket)

    def disconnect(self, game_id: int, websocket: WebSocket) -> None:
        connections = self.active_connections.get(game_id, [])
        if websocket in connections:
            connections.remove(websocket)
        if not connections and game_id in self.active_connections:
            del self.active_connections[game_id]

    async def broadcast_json(self, game_id: int, message: dict) -> None:
        for connection in self.active_connections.get(game_id, []):
            await connection.send_json(message)


manager = ConnectionManager()
