"""Convert a validated project into a deterministic timeline plan."""
from __future__ import annotations

from typing import Any

from .project import PRESETS


def build_plan(project: dict[str, Any]) -> dict[str, Any]:
    width, height = PRESETS[project.get("preset", "landscape")]
    cursor = 0.0
    scenes = []
    for index, scene in enumerate(project["scenes"]):
        duration = float(scene["duration"])
        scenes.append({
            "index": index,
            "type": scene["type"],
            "src": scene["src"],
            "start": round(cursor, 3),
            "duration": duration,
            "end": round(cursor + duration, 3),
        })
        cursor += duration
    return {
        "title": project["title"],
        "width": width,
        "height": height,
        "fps": int(project.get("fps", 30)),
        "duration": round(cursor, 3),
        "scenes": scenes,
        "audio": project.get("audio"),
    }
