# PID Control Simulation

A focused, production-structured project for Task 2 of the Progree robotics & automation internship: a closed-loop PID controller steering a virtual robot along a 2D target path — with both a Streamlit UI and a FastAPI backend built on the same shared logic.

## Overview

A robot starts offset from a target path (a figure-eight or sine wave) and is steered back onto it by independent PID controllers on the X and Y tracking error. Tune Kp, Ki, and Kd live and watch tracking error (RMSE) respond. The simulation logic lives in `src/`, framework-agnostic, so the same code powers both the interactive UI and the documented REST endpoint.

## Features

- Two target paths: Figure-Eight, Sine Wave
- Live Kp / Ki / Kd sliders with a Plotly chart showing target vs. actual path
- RMSE metric for objective tracking accuracy
- Reset button to restart the simulation
- REST API (`POST /pid/simulate`) returning full path arrays + RMSE
- All configuration lives in `.env`, nothing environment-specific is hardcoded

## Tech Stack

**Simulation / math** — NumPy
**Visualization** — Plotly
**Frontend** — Streamlit
**API** — FastAPI, Pydantic, Uvicorn
**Config** — python-dotenv
**Testing** — pytest, httpx
**Tooling** — Black, isort, flake8, pre-commit
**Deployment** — Docker, Docker Compose, GitHub Actions

## Installation

### Prerequisites

- Python 3.10 or newer
- pip

### Option A — One-command setup

```bash
git clone <your-repo-url>
cd task2_pid_control_simulation
./run.sh        # macOS/Linux
run.bat         # Windows — double-click, or run from Command Prompt/PowerShell
```

This creates the virtual environment, installs dependencies, copies `.env.example` to `.env`, and starts the Streamlit app.

### Option B — Manual setup

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python run.py app                # http://localhost:8501
python run.py api                # http://localhost:8002/docs (separate terminal)
```

### Option C — Docker

```bash
docker-compose up --build
# Streamlit: http://localhost:8501
# API:       http://localhost:8002/docs
```

### VS Code

Open the folder and run the **"Full Setup"** task from the command palette (`Tasks: Run Task`), or use the debug configurations in `.vscode/launch.json` directly.

## Usage

```bash
curl -X POST http://127.0.0.1:8002/pid/simulate \
  -H "Content-Type: application/json" \
  -d '{"shape": "Figure-Eight", "kp": 0.9, "ki": 0.05, "kd": 0.15}'
```

```json
{
  "target_x": [...],
  "target_y": [...],
  "actual_x": [...],
  "actual_y": [...],
  "rmse": 4.821
}
```

## Project Structure

```
task2_pid_control_simulation/
├── config/settings.py         # all environment-driven configuration
├── src/pid_control.py         # PID controller + path simulation logic
├── api/main.py                # FastAPI backend
├── app/streamlit_app.py       # Streamlit frontend
├── tests/test_pipeline.py      # unit + API tests
├── .vscode/                    # tasks, launch configs, settings
├── run.py / run.sh / run.bat   # entry points
└── docker-compose.yml
```

## API Reference

Full interactive docs at `/docs` once the server is running.

| Method | Endpoint       | What it does                                  |
| ------ | ---------------- | ------------------------------------------------ |
| GET    | `/health`         | Health check                                      |
| GET    | `/model-info`      | Task name and valid path shapes                   |
| POST   | `/pid/simulate`     | Runs the PID simulation, returns paths + RMSE     |

## Testing

```bash
pytest tests/ -v
```

Covers PID controller math (proportional/integral behavior), convergence with higher Kp, output-shape consistency, and every API endpoint including validation errors.

## Roadmap

- Add more target-path shapes (circle, spiral, waypoint list)
- Add adjustable actuator noise / disturbance for a more realistic simulation
- Auto-tune Kp/Ki/Kd (e.g. Ziegler-Nichols) as a one-click option

## License

MIT — see `LICENSE`.

## Author

Akbar Ali
BCS Artificial Intelligence student, Abdul Wali Khan University Mardan
