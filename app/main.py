import asyncio
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import init_db
from app.services.device_manager import DeviceManager
from app.services.monitoring_service import MonitoringService
from app.api import system, devices

# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database
    init_db()

    # Register main server event loop for WebSocket broadcast
    MonitoringService.set_event_loop(asyncio.get_running_loop())

    # Start GameServer room physics loops
    try:
        from app.services.game_server import GameServer
        GameServer.get_instance().start_all_rooms(asyncio.get_running_loop())
    except Exception as e:
        pass

    # Background task for checking device heartbeat timeouts
    timeout_task = asyncio.create_task(heartbeat_timeout_watcher())
    yield
    timeout_task.cancel()
    try:
        await timeout_task
    except asyncio.CancelledError:
        pass

async def heartbeat_timeout_watcher():
    """Periodically marks devices without recent heartbeats as disconnected."""
    while True:
        try:
            await asyncio.sleep(3.0)
            DeviceManager.check_timeouts()
        except asyncio.CancelledError:
            break
        except Exception as e:
            await asyncio.sleep(2.0)

app = FastAPI(
    title="CloudArena Local Communication & Research Platform",
    description="Local device communication, high-performance file transfer, and compression research laboratory.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local network and mobile devices
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "frontend" / "static"
TEMPLATES_DIR = APP_DIR / "frontend" / "templates"

# Mount static assets
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Include Core API Routers
app.include_router(system.health_router)
app.include_router(system.router)
app.include_router(devices.router)

# Lazy/conditional inclusion of further stage routers if available
try:
    from app.api import transfers
    app.include_router(transfers.router)
except ImportError:
    pass

try:
    from app.api import monitoring
    app.include_router(monitoring.router)
except ImportError:
    pass

try:
    from app.api import baseline_api
    app.include_router(baseline_api.router)
except ImportError:
    pass

try:
    from app.api import benchmarks
    app.include_router(benchmarks.router)
except ImportError:
    pass

try:
    from app.api import game
    app.include_router(game.router)
    app.include_router(game.ws_router)
except ImportError:
    pass

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    """Serves the main CloudArena dashboard."""
    index_file = TEMPLATES_DIR / "index.html"
    return FileResponse(index_file)
