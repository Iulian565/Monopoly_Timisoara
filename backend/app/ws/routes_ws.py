from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.ws.connection_manager import manager


router = APIRouter(prefix="/ws", tags=["websocket"])


@router.websocket("/games/{game_id}")
async def game_websocket(game_id: int, websocket: WebSocket):
    await manager.connect(game_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            await manager.broadcast_json(game_id, {"game_id": game_id, "payload": data})
    except WebSocketDisconnect:
        manager.disconnect(game_id, websocket)
