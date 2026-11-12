#!/usr/bin/env python3
"""Central 3-D formation geometry profiles.

`legacy` preserves the historical 60 m training configuration.  `safe60` is the
first small-formation profile that keeps every tetrahedral slot below the 60 m
safety ceiling.  Profiles are explicit; the caller must not silently mix a
training altitude bound with a different deployment safety ceiling.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Mapping

import numpy as np

FORMATION_PROFILES: Dict[str, Dict[str, Any]] = {
    "legacy": {
        "description": "historical 60 m-radius training profile",
        "formation_radius": 60.0,
        "max_altitude": 100.0,
        "safety_z_max": 100.0,
        "formation_threshold": 25.0,
        "follow_error_threshold": 30.0,
        "terminal_follow_error_threshold": 30.0,
    },
    "safe60": {
        "description": "20 m tetrahedron inside the 60 m safety envelope",
        "formation_radius": 20.0,
        "max_altitude": 60.0,
        "safety_z_max": 60.0,
        "formation_threshold": 8.0,
        "follow_error_threshold": 12.0,
        "terminal_follow_error_threshold": 12.0,
    },
}


def apply_formation_profile(cfg: Mapping[str, Any], profile_name: str) -> Dict[str, Any]:
    if profile_name not in FORMATION_PROFILES:
        raise ValueError(
            f"unknown formation profile {profile_name!r}; "
            f"expected one of {sorted(FORMATION_PROFILES)}"
        )
    out = dict(cfg)
    profile = FORMATION_PROFILES[profile_name]
    for key in (
        "formation_radius",
        "max_altitude",
        "formation_threshold",
        "follow_error_threshold",
        "terminal_follow_error_threshold",
    ):
        out[key] = float(profile[key])
    out["start_position_bounds"] = [
        float(out["start_position_bounds"][0]),
        float(out["start_position_bounds"][1]),
        float(out["start_position_bounds"][2]),
        float(out["start_position_bounds"][3]),
        float(out["start_position_bounds"][4]),
        float(profile["max_altitude"]),
    ]
    out["formation_profile"] = profile_name
    out["safety_envelope"] = {
        "abs_xy": float(out.get("safety_envelope", {}).get("abs_xy", 300.0)),
        "z_min": 0.0,
        "z_max": float(profile["safety_z_max"]),
    }
    validate_formation_profile(out)
    return out


def validate_formation_profile(cfg: Mapping[str, Any]) -> None:
    radius = float(cfg["formation_radius"])
    min_alt = float(cfg["min_altitude"])
    max_alt = float(cfg["max_altitude"])
    safety_z_max = float(cfg.get("safety_envelope", {}).get("z_max", max_alt))
    if radius <= 0.0:
        raise ValueError("formation_radius must be positive")
    if min_alt >= max_alt:
        raise ValueError("min_altitude must be below max_altitude")
    if safety_z_max > max_alt:
        raise ValueError("safety_z_max cannot exceed the training max_altitude")

    offsets = np.asarray(
        [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], dtype=np.float32
    ) / math.sqrt(3.0)
    max_vertical_offset = radius * float(np.max(np.abs(offsets[:, 2])))
    leader_points = [cfg["leader_start"], cfg["leader_target"]]
    for name, point in zip(("leader_start", "leader_target"), leader_points):
        z = float(point[2])
        slot_min = z - max_vertical_offset
        slot_max = z + max_vertical_offset
        if slot_min < min_alt:
            raise ValueError(
                f"{name} produces a tetrahedral slot below min_altitude: {slot_min:.3f}"
            )
        if slot_max > max_alt:
            raise ValueError(
                f"{name} produces a tetrahedral slot above max_altitude: {slot_max:.3f}"
            )
        if slot_max > safety_z_max:
            raise ValueError(
                f"{name} produces a tetrahedral slot above the safety ceiling: "
                f"{slot_max:.3f} > {safety_z_max:.3f}"
            )
    threshold = float(cfg["formation_threshold"])
    if not 0.0 < threshold <= radius:
        raise ValueError("formation_threshold must be in (0, formation_radius]")
    for key in ("follow_error_threshold", "terminal_follow_error_threshold"):
        if float(cfg[key]) <= 0.0:
            raise ValueError(f"{key} must be positive")
