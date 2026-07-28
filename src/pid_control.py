"""Closed-loop PID control simulation logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from config.settings import settings


@dataclass
class PIDController:
    """A textbook PID controller with clamped, discrete-time integration."""

    kp: float
    ki: float
    kd: float
    integral: float = 0.0
    prev_error: float = 0.0

    def step(self, error: float, dt: float) -> float:
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt if dt > 0 else 0.0
        self.prev_error = error
        return self.kp * error + self.ki * self.integral + self.kd * derivative


def generate_target_path(
    shape: str, n_points: int = settings.PID_SIM_POINTS
) -> Tuple[np.ndarray, np.ndarray]:
    """Generate a target path for the robot to follow.

    shape: "Figure-Eight" or "Sine Wave" (falls back to Sine Wave if unrecognized).
    """
    t = np.linspace(0, 4 * np.pi, n_points)
    if shape == "Figure-Eight":
        x = 10 * np.sin(t)
        y = 10 * np.sin(t) * np.cos(t)
    else:
        x = np.linspace(-15, 15, n_points)
        y = 8 * np.sin(x / 2)
    return x, y


def simulate_path_following(
    target_x: np.ndarray,
    target_y: np.ndarray,
    kp: float,
    ki: float,
    kd: float,
    dt: float = settings.PID_DT,
    max_step: float = settings.PID_MAX_STEP,
    start_offset: float = settings.PID_START_OFFSET,
) -> Tuple[np.ndarray, np.ndarray]:
    """Simulate a robot chasing target_x/target_y using independent PID
    controllers on the X and Y error, with actuator-rate limiting."""
    n = len(target_x)
    actual_x = np.zeros(n)
    actual_y = np.zeros(n)
    actual_x[0] = target_x[0] + start_offset
    actual_y[0] = target_y[0] - start_offset

    pid_x = PIDController(kp, ki, kd)
    pid_y = PIDController(kp, ki, kd)

    for i in range(1, n):
        err_x = target_x[i] - actual_x[i - 1]
        err_y = target_y[i] - actual_y[i - 1]

        cmd_x = np.clip(pid_x.step(err_x, dt), -max_step, max_step)
        cmd_y = np.clip(pid_y.step(err_y, dt), -max_step, max_step)

        actual_x[i] = actual_x[i - 1] + cmd_x * dt
        actual_y[i] = actual_y[i - 1] + cmd_y * dt

    return actual_x, actual_y


def tracking_rmse(
    target_x: np.ndarray, target_y: np.ndarray, actual_x: np.ndarray, actual_y: np.ndarray
) -> float:
    return float(np.sqrt(np.mean((target_x - actual_x) ** 2 + (target_y - actual_y) ** 2)))
