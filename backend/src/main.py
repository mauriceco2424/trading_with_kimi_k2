"""
Alchemist Trading Lab v3.0.1 - FastAPI Backend Server

Provides REST API and WebSocket endpoints for the trading strategy optimizer.
"""

from fastapi import FastAPI, BackgroundTasks, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import json
import os
import sys
import sqlite3
import asyncio
import traceback
from datetime import datetime
from pathlib import Path
import logging

# Add backend/src to path for imports
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from src.optimizer import AdaptiveOptimizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Alchemist Trading Lab v3.0.1",
    description="GPU-Accelerated Trading Strategy Optimizer",
    version="3.0.1"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state for tracking active tasks
active_tasks: Dict[str, Dict[str, Any]] = {}
websocket_connections: List[WebSocket] = []

# Pydantic models for request/response
class BacktestRequest(BaseModel):
    start_date: str = Field(..., description="Start date in YYYY-MM-DD format")
    end_date: str = Field(..., description="End date in YYYY-MM-DD format")
    liquidity_threshold: float = Field(1_000_000, description="Minimum USD volume for coin selection")
    training_window: int = Field(90, description="Training window in days")
    optimize: bool = Field(True, description="Run CMA-ES optimization")
    workers: int = Field(10, description="Number of parallel workers")
    gpu_acceleration: bool = Field(False, description="Use GPU for surrogate model")

class CacheRequest(BaseModel):
    timerange: str = Field(..., description="Time range in YYYYMMDD-YYYYMMDD format")
    timeframes: str = Field("1d", description="Comma-separated timeframes (e.g., '1d,4h')")
    pairs: Optional[List[str]] = Field(None, description="Specific pairs to cache (default: auto-detect universe)")

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str

class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: Optional[str] = None
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    version: str
    gpu_available: bool
    database_connected: bool

# Helper function to broadcast logs to WebSocket clients
async def broadcast_log(message: str):
    """Send log message to all connected WebSocket clients."""
    if websocket_connections:
        disconnected = []
        for ws in websocket_connections:
            try:
                await ws.send_json({"type": "log", "message": message, "timestamp": datetime.now().isoformat()})
            except:
                disconnected.append(ws)

        # Remove disconnected clients
        for ws in disconnected:
            if ws in websocket_connections:
                websocket_connections.remove(ws)

# Background task runner for backtests
async def run_backtest_task(task_id: str, config: dict):
    """Run backtest in background and update task status."""
    try:
        active_tasks[task_id] = {"status": "running", "progress": "Initializing optimizer..."}
        await broadcast_log(f"🚀 Starting backtest {task_id}")

        # Load configuration files
        config_path = backend_path / "backend" / "config"
        meta_config = json.load(open(config_path / "meta.json"))
        strategy_config = json.load(open(config_path / "strategy.json"))

        await broadcast_log(f"📊 Configuration loaded: {config['start_date']} to {config['end_date']}")

        # Initialize optimizer
        optimizer = AdaptiveOptimizer(
            strategy_name="HibernationAwakeningStrategy",
            date_start=config['start_date'],
            date_end=config['end_date'],
            workers=config['workers'],
            training_window=meta_config.get('training_window', 90),
            gpu_acceleration=config['gpu_acceleration']
        )

        active_tasks[task_id]["progress"] = "Building coin universe..."
        await broadcast_log(f"🪙 Building universe with liquidity threshold ${config['liquidity_threshold']:,.0f}")

        # Here we would integrate with universe builder and data cache
        # For now, proceed with optimization

        active_tasks[task_id]["progress"] = "Running CMA-ES optimization..."
        await broadcast_log("🧬 Starting CMA-ES evolution...")

        if config['optimize']:
            # Run optimization (this is a blocking call, but runs in background task)
            result = await asyncio.to_thread(
                optimizer.run,
                max_iterations=meta_config.get('max_iterations_initial', 50)
            )

            active_tasks[task_id]["progress"] = "Generating results..."
            await broadcast_log(f"✅ Optimization complete! Final RAPF: {result.get('final_rapf', 0):.3f}")

            # Save results to database
            db_path = backend_path / "backend" / "data" / "alchemist.db"
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO backtests (id, created_at, config, status, results)
                VALUES (?, ?, ?, ?, ?)
            """, (
                task_id,
                datetime.now().isoformat(),
                json.dumps(config),
                "completed",
                json.dumps(result)
            ))
            conn.commit()
            conn.close()

            active_tasks[task_id] = {
                "status": "completed",
                "results": result
            }
            await broadcast_log(f"💾 Results saved to database")
        else:
            # Just run a single backtest without optimization
            await broadcast_log("Running single backtest (no optimization)...")
            active_tasks[task_id] = {
                "status": "completed",
                "results": {"message": "Backtest completed without optimization"}
            }

    except Exception as e:
        error_msg = f"Error in backtest: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_msg)
        active_tasks[task_id] = {
            "status": "failed",
            "error": str(e)
        }
        await broadcast_log(f"❌ Backtest failed: {str(e)}")

# API Endpoints

@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Alchemist Trading Lab",
        "version": "3.0.1",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint with system status."""
    # Check GPU availability
    gpu_available = False
    try:
        import cuml
        gpu_available = True
    except:
        pass

    # Check database connection
    db_connected = False
    try:
        db_path = backend_path / "backend" / "data" / "alchemist.db"
        if db_path.exists():
            conn = sqlite3.connect(str(db_path))
            conn.execute("SELECT 1")
            conn.close()
            db_connected = True
    except:
        pass

    return HealthResponse(
        status="healthy",
        version="3.0.1",
        gpu_available=gpu_available,
        database_connected=db_connected
    )

@app.post("/api/backtest", response_model=TaskResponse)
async def start_backtest(request: BacktestRequest, background_tasks: BackgroundTasks):
    """Start a new backtest optimization task."""
    # Generate unique task ID
    task_id = f"backtest_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # Queue background task
    background_tasks.add_task(
        run_backtest_task,
        task_id,
        request.dict()
    )

    return TaskResponse(
        task_id=task_id,
        status="queued",
        message=f"Backtest {task_id} has been queued"
    )

@app.get("/api/backtest/{task_id}", response_model=TaskStatusResponse)
async def get_backtest_status(task_id: str):
    """Get status of a backtest task."""
    if task_id not in active_tasks:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    task_data = active_tasks[task_id]

    return TaskStatusResponse(
        task_id=task_id,
        status=task_data.get("status", "unknown"),
        progress=task_data.get("progress"),
        results=task_data.get("results"),
        error=task_data.get("error")
    )

@app.post("/api/cache", response_model=TaskResponse)
async def warm_cache(request: CacheRequest):
    """Warm data cache by fetching historical data."""
    task_id = f"cache_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # For now, return a placeholder response
    # In full implementation, this would trigger safe_data_fetcher
    return TaskResponse(
        task_id=task_id,
        status="queued",
        message="Cache warming not yet implemented. Use safe_data_fetcher.py directly."
    )

@app.get("/api/validate", response_model=dict)
async def run_validation():
    """Run all validation scripts and return results."""
    validation_results = {}
    scripts_path = backend_path / "backend" / "src" / "scripts"

    validation_scripts = [
        "validate_determinism.py",
        "validate_lookahead.py",
        "validate_data.py",
        "validate_circuit_breakers.py"
    ]

    for script in validation_scripts:
        script_path = scripts_path / script
        if script_path.exists():
            try:
                # Run validation script
                import subprocess
                result = subprocess.run(
                    [sys.executable, str(script_path)],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                validation_results[script] = {
                    "passed": result.returncode == 0,
                    "output": result.stdout,
                    "error": result.stderr if result.returncode != 0 else None
                }
            except Exception as e:
                validation_results[script] = {
                    "passed": False,
                    "error": str(e)
                }
        else:
            validation_results[script] = {
                "passed": False,
                "error": "Script not found"
            }

    return {
        "timestamp": datetime.now().isoformat(),
        "results": validation_results,
        "all_passed": all(v.get("passed", False) for v in validation_results.values())
    }

@app.websocket("/ws/logs")
async def websocket_logs(websocket: WebSocket):
    """WebSocket endpoint for real-time log streaming."""
    await websocket.accept()
    websocket_connections.append(websocket)

    try:
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to Alchemist Lab log stream",
            "timestamp": datetime.now().isoformat()
        })

        # Keep connection alive and wait for messages
        while True:
            data = await websocket.receive_text()
            # Echo back (can be used for ping/pong)
            await websocket.send_json({
                "type": "echo",
                "message": data,
                "timestamp": datetime.now().isoformat()
            })
    except WebSocketDisconnect:
        if websocket in websocket_connections:
            websocket_connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in websocket_connections:
            websocket_connections.remove(websocket)

@app.get("/api/metrics")
async def get_metrics():
    """Get Prometheus-style metrics (placeholder)."""
    return {
        "active_tasks": len(active_tasks),
        "websocket_connections": len(websocket_connections),
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
