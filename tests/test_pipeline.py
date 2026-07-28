"""
Test suite for the PID Control Simulation.

Run with:
    pytest tests/ -v
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from fastapi.testclient import TestClient

from api.main import app
from config.settings import settings
from src.pid_control import PIDController, generate_target_path, simulate_path_following, tracking_rmse

client = TestClient(app)


# --------------------------------------------------------------------------
# Core logic
# --------------------------------------------------------------------------
@pytest.mark.parametrize("shape", ["Figure-Eight", "Sine Wave"])
def test_generate_target_path_shapes(shape):
    x, y = generate_target_path(shape, n_points=50)
    assert len(x) == len(y) == 50


def test_generate_target_path_unknown_shape_falls_back_to_sine():
    x, y = generate_target_path("Unknown Shape", n_points=20)
    assert len(x) == 20


def test_pid_controller_step_proportional_only():
    pid = PIDController(kp=2.0, ki=0.0, kd=0.0)
    output = pid.step(error=1.0, dt=0.1)
    assert output == pytest.approx(2.0)


def test_pid_controller_accumulates_integral():
    pid = PIDController(kp=0.0, ki=1.0, kd=0.0)
    pid.step(error=1.0, dt=1.0)
    output = pid.step(error=1.0, dt=1.0)
    assert output == pytest.approx(2.0)  # integral = 1 + 1


def test_pid_tracking_improves_with_higher_kp():
    target_x, target_y = generate_target_path("Sine Wave", n_points=100)
    low_x, low_y = simulate_path_following(target_x, target_y, kp=0.05, ki=0.0, kd=0.0)
    high_x, high_y = simulate_path_following(target_x, target_y, kp=1.0, ki=0.0, kd=0.0)

    rmse_low = tracking_rmse(target_x, target_y, low_x, low_y)
    rmse_high = tracking_rmse(target_x, target_y, high_x, high_y)

    assert rmse_high < rmse_low


def test_pid_output_shapes_match_input():
    target_x, target_y = generate_target_path("Figure-Eight", n_points=64)
    actual_x, actual_y = simulate_path_following(target_x, target_y, 0.9, 0.05, 0.15)
    assert actual_x.shape == target_x.shape
    assert actual_y.shape == target_y.shape


def test_tracking_rmse_zero_when_paths_match():
    target_x, target_y = generate_target_path("Sine Wave", n_points=30)
    assert tracking_rmse(target_x, target_y, target_x, target_y) == 0.0


# --------------------------------------------------------------------------
# API endpoints
# --------------------------------------------------------------------------
def test_api_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_api_model_info():
    resp = client.get("/model-info")
    assert resp.status_code == 200
    assert "Figure-Eight" in resp.json()["valid_shapes"]


def test_api_pid_simulate():
    resp = client.post("/pid/simulate", json={"shape": "Sine Wave", "kp": 0.9, "ki": 0.05, "kd": 0.15})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["target_x"]) == len(body["actual_x"])
    assert body["rmse"] >= 0


def test_api_pid_simulate_rejects_invalid_shape():
    resp = client.post("/pid/simulate", json={"shape": "Circle", "kp": 0.9, "ki": 0.05, "kd": 0.15})
    assert resp.status_code == 422


def test_api_pid_simulate_rejects_negative_gain():
    resp = client.post("/pid/simulate", json={"shape": "Sine Wave", "kp": -1.0, "ki": 0.05, "kd": 0.15})
    assert resp.status_code == 422
