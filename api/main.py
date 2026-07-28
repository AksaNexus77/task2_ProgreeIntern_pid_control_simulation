"""
FastAPI backend — Closed-Loop PID Control Simulation.

Full interactive docs at /docs once the server is running.

Run directly with:
    uvicorn api.main:app --reload --port 8002

Or via the project entry point:
    python run.py api
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config.settings import settings
from src.pid_control import generate_target_path, simulate_path_following, tracking_rmse

app = FastAPI(
    title=settings.APP_TITLE,
    description="REST API for running a closed-loop PID path-tracking simulation.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PIDRequest(BaseModel):
    shape: str = Field("Figure-Eight", description="'Figure-Eight' or 'Sine Wave'")
    kp: float = Field(settings.PID_DEFAULT_KP, ge=0)
    ki: float = Field(settings.PID_DEFAULT_KI, ge=0)
    kd: float = Field(settings.PID_DEFAULT_KD, ge=0)


class PIDResponse(BaseModel):
    target_x: List[float]
    target_y: List[float]
    actual_x: List[float]
    actual_y: List[float]
    rmse: float


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "app": settings.APP_TITLE}


@app.get("/model-info")
def model_info() -> dict:
    return {"task": "pid-control-simulation", "valid_shapes": list(settings.VALID_SHAPES)}


@app.post("/pid/simulate", response_model=PIDResponse)
def pid_simulate(payload: PIDRequest) -> PIDResponse:
    if payload.shape not in settings.VALID_SHAPES:
        raise HTTPException(
            status_code=422,
            detail=f"shape must be one of {settings.VALID_SHAPES}",
        )
    target_x, target_y = generate_target_path(payload.shape)
    actual_x, actual_y = simulate_path_following(target_x, target_y, payload.kp, payload.ki, payload.kd)
    rmse = tracking_rmse(target_x, target_y, actual_x, actual_y)
    return PIDResponse(
        target_x=target_x.tolist(), target_y=target_y.tolist(),
        actual_x=actual_x.tolist(), actual_y=actual_y.tolist(), rmse=rmse,
    )
