#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared 3D action smoothing and velocity-command math.

The training environment and the PX4 bridge must apply the same order:
clip -> action low-pass/rate limit -> near-target scale -> leader-velocity
feed-forward -> horizontal/vertical speed limits.
"""
from __future__ import annotations

import numpy as np


def smooth_action(
    prev_action: np.ndarray,
    action: np.ndarray,
    dt: float,
    tau: float,
    max_delta: float = 0.0,
) -> np.ndarray:
    """First-order low-pass followed by an L2 rate limit on the action vector."""
    action = np.asarray(action, dtype=np.float32)
    prev = np.asarray(prev_action, dtype=np.float32)
    if prev.shape != action.shape:
        prev = np.broadcast_to(prev, action.shape).astype(np.float32)
    tau = float(tau)
    if tau > 0.0:
        alpha = 1.0 - np.exp(-float(dt) / tau)
        smoothed = prev + alpha * (action - prev)
    else:
        smoothed = action.copy()
    max_delta = float(max_delta)
    if max_delta > 0.0:
        delta = smoothed - prev
        norm = np.linalg.norm(delta, axis=-1, keepdims=True)
        scale = np.minimum(1.0, max_delta / np.maximum(norm, 1e-12))
        smoothed = prev + delta * scale
    return smoothed.astype(np.float32)


def smooth_actions(
    prev_actions: np.ndarray,
    actions: np.ndarray,
    dt: float,
    tau: float,
    max_delta: float = 0.0,
) -> np.ndarray:
    """Batch wrapper used by the ROS bridge."""
    return smooth_action(prev_actions, actions, dt, tau, max_delta)


def feedforward_velocity(
    v_actual: np.ndarray,
    action: np.ndarray,
    leader_vel: np.ndarray,
    near_scale: np.ndarray,
    act_scale: float,
    dt: float,
    k_ff: float,
    following_active: bool = False,
) -> np.ndarray:
    """v_target = v + a*act_scale*dt*near_scale + k_ff*(v_leader-v).

    Feed-forward is gated by `following_active`: during assembly the leader is
    normally stationary, and applying a velocity term there would remove the
    legacy velocity increment. At k_ff=1 during following this becomes
    `v_leader + a*act_scale*dt*near_scale`.
    """
    v = np.asarray(v_actual, dtype=np.float32)
    a = np.asarray(action, dtype=np.float32)
    leader = np.asarray(leader_vel, dtype=np.float32)
    if leader.ndim == 1:
        leader = leader[None, :]
    near = np.asarray(near_scale, dtype=np.float32)
    if near.ndim == 0:
        near = np.full_like(a, float(near))
    elif near.ndim == 1:
        near = near[:, None]
    if near.ndim == 2 and near.shape[1] == 1:
        near = np.broadcast_to(near, a.shape)
    out = v + a * float(act_scale) * float(dt) * near
    if following_active and float(k_ff) != 0.0:
        out = out + float(k_ff) * (leader - v)
    return out.astype(np.float32)


def limit_velocity_3d(
    v_cmd: np.ndarray,
    max_speed: float,
    max_vertical_speed: float,
) -> np.ndarray:
    """Apply the same split-axis limits as the 3D training environment."""
    arr = np.asarray(v_cmd, dtype=np.float32)
    squeeze = arr.ndim == 1
    out = np.atleast_2d(arr).copy()
    h_speed = np.linalg.norm(out[:, :2], axis=1, keepdims=True)
    safe_h = np.maximum(h_speed, 1e-8)
    factor = np.minimum(1.0, float(max_speed) / safe_h)
    out[:, :2] = out[:, :2] * factor
    out[:, 2] = np.clip(out[:, 2], -float(max_vertical_speed),
                        float(max_vertical_speed))
    return out[0] if squeeze else out
