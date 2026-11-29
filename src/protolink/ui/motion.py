"""Motion settings for the A shell.

One place decides animation durations and whether motion is reduced. Widgets ask
``duration(name)`` instead of hard-coding milliseconds, so enabling "减少动效"
(``prefers-reduced-motion`` equivalent) turns every transition into an instant
state change while keeping the final state and status colors.

Enable via environment ``PROTOLINK_REDUCED_MOTION=1`` or the persisted setting
``ui/reduced_motion``.
"""
from __future__ import annotations

import os

# Milestones mirror resources/tokens.json `motion.duration`.
MOTION = {
    "instant": 80,
    "fast": 120,
    "base": 180,
    "page": 220,
    "drawer": 220,
    "toast": 200,
    "rowArrival": 480,
    "note": 180,
    "fold": 160,
    "dotPulse": 2800,
}

_reduced_override: bool | None = None


def set_reduced_motion(enabled: bool | None) -> None:
    """Force reduced motion on/off (None = fall back to env/setting)."""
    global _reduced_override
    _reduced_override = None if enabled is None else bool(enabled)


def is_reduced_motion() -> bool:
    if _reduced_override is not None:
        return _reduced_override
    env = os.environ.get("PROTOLINK_REDUCED_MOTION", "").strip().lower()
    if env in {"1", "true", "yes", "on"}:
        return True
    try:
        from PySide6.QtCore import QSettings

        settings = QSettings("ProtoLink", "ProtoLink")
        value = settings.value("ui/reduced_motion", False)
        if isinstance(value, str):
            return value.strip().lower() in {"1", "true", "yes", "on"}
        return bool(value)
    except Exception:
        return False


def duration(name: str) -> int:
    """Milliseconds for a named motion; 0 when reduced motion is on."""
    if is_reduced_motion():
        return 0
    return MOTION.get(name, MOTION["base"])
