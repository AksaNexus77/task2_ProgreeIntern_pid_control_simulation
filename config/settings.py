"""
Central, environment-driven configuration for the PID Control Simulation.
Nothing environment-specific is hardcoded elsewhere — every tunable value
used by src/, app/, and api/ is read from here, and every value here can be
overridden via a .env file (see .env.example).
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


def _get_int(name: str, default: int) -> int:
    return int(os.getenv(name, default))


def _get_float(name: str, default: float) -> float:
    return float(os.getenv(name, default))


class Settings:
    # --- App / branding ---
    APP_TITLE: str = os.getenv("APP_TITLE", "PID Control Simulation")

    # --- Ports ---
    STREAMLIT_PORT: int = _get_int("STREAMLIT_PORT", 8501)
    API_PORT: int = _get_int("API_PORT", 8002)
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")

    # --- PID defaults ---
    PID_DEFAULT_KP: float = _get_float("PID_DEFAULT_KP", 0.9)
    PID_DEFAULT_KI: float = _get_float("PID_DEFAULT_KI", 0.05)
    PID_DEFAULT_KD: float = _get_float("PID_DEFAULT_KD", 0.15)
    PID_SIM_POINTS: int = _get_int("PID_SIM_POINTS", 400)
    PID_DT: float = _get_float("PID_DT", 0.1)
    PID_MAX_STEP: float = _get_float("PID_MAX_STEP", 3.0)
    PID_START_OFFSET: float = _get_float("PID_START_OFFSET", 3.0)

    VALID_SHAPES: tuple = ("Figure-Eight", "Sine Wave")


settings = Settings()
