import asyncio
from pathlib import Path

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .engine import GameEngine
from .models import AIQueryPayload, InputPayload, SpawnPayload
from app.patterns import (
    CommandInvoker,
    GameFacade,
    WebSocketInputAdapter,
    AIOrchestrator,
)

app = FastAPI(title="Mini Game Physics & Loop Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Motor ve tasarım kalıbı nesneleri tanımlanır
engine = GameEngine()
game = GameFacade(engine)

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ai_assistant = AIOrchestrator(PROJECT_ROOT, engine, game)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "running": engine.running}


@app.get("/api/state")
def get_state():
    return game.get_snapshot()


@app.post("/api/control/{action}")
def control_action(action: str):
    try:
        return game.control(action)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/spawn")
def spawn_enemy(payload: SpawnPayload):
    try:
        return game.spawn_enemy(payload.enemy_type)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/input")
def set_input(payload: InputPayload):
    return game.set_input(payload.mx, payload.my)


@app.post("/api/attack")
def trigger_attack():
    return game.attack()


@app.get("/api/scene/objects")
def get_scene_objects():
    return game.get_scene_objects()


@app.post("/api/ai/query")
def query_ai(payload: AIQueryPayload):
    return ai_assistant.query(payload.query)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    invoker = CommandInvoker()
    try:
        await websocket.send_json(engine.get_snapshot())
        while True:
            try:
                msg = await asyncio.wait_for(websocket.receive_json(), timeout=1.0 / 60.0)
                mtype = msg.get("type")
                if mtype == "input":
                    invoker.enqueue(WebSocketInputAdapter.to_command(msg))
                    invoker.run_all(engine)
                elif mtype == "attack":
                    engine.player.attack(engine)
                elif mtype == "spawn":
                    game.spawn_enemy(str(msg.get("enemy_type", "goblin")))
                elif mtype == "toggle_run":
                    engine.running = bool(msg.get("running", not engine.running))
                elif mtype == "step":
                    snap = engine.step(1.0 / 60.0)
                    await websocket.send_json(snap)
                    continue
                elif mtype == "reset":
                    engine.reset()
            except asyncio.TimeoutError:
                pass
            except ValueError as error:
                await websocket.send_json({"type": "error", "detail": str(error)})

            if engine.running:
                snap = engine.step(1.0 / 60.0)
                await websocket.send_json(snap)
    except (WebSocketDisconnect, RuntimeError):
        pass


if FRONTEND_DIR.exists():
    @app.get("/")
    def serve_index():
        return FileResponse(FRONTEND_DIR / "index.html")

    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")