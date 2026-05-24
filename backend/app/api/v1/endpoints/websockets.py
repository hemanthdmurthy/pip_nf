from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Optional
import json

from app.core.websocket_manager import ws_manager

router = APIRouter()

@router.websocket("/{user_id}")
async def global_websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    MODULE_17_WEBSOCKET_SYSTEM
    Global WebSocket endpoint for live notifications and realtime updates.
    """
    await ws_manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive and listen for incoming client actions
            data = await websocket.receive_text()
            
            try:
                payload = json.loads(data)
                
                # Example: Client sends a coding session heartbeat
                if payload.get("type") == "coding_heartbeat":
                    # You could track active presence or pair-programming sync here
                    pass
                
            except json.JSONDecodeError:
                pass
                
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, user_id)
