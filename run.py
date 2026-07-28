"""
Unified entry point for the PID Control Simulation.

Usage:
    python run.py app       # launch the Streamlit frontend
    python run.py api       # launch the FastAPI backend (uvicorn)
    python run.py test      # run the test suite
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def run_app() -> None:
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(ROOT_DIR / "app" / "streamlit_app.py")],
        check=True,
    )


def run_api() -> None:
    from config.settings import settings

    subprocess.run(
        [
            sys.executable, "-m", "uvicorn", "api.main:app",
            "--host", settings.API_HOST, "--port", str(settings.API_PORT), "--reload",
        ],
        check=True,
        cwd=str(ROOT_DIR),
    )


def run_tests() -> None:
    subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v"], check=True, cwd=str(ROOT_DIR))


COMMANDS = {"app": run_app, "api": run_api, "test": run_tests}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(f"Usage: python run.py [{'|'.join(COMMANDS)}]")
        sys.exit(1)
    COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    main()
