"""Project manifest loading and validation."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PRESETS = {
    "vertical": (1080, 1920),
    "landscape": (1920, 1080),
    "square": (1080, 1080),
}


class ProjectError(ValueError):
    """Raised when a project manifest is invalid."""


def load_project(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ProjectError(f"Cannot read project file: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ProjectError(f"Invalid JSON at line {exc.lineno}: {exc.msg}") from exc
    validate_project(data, source.parent)
    data["_project_dir"] = str(source.parent)
    return data


def validate_project(data: Any, project_dir: Path | None = None) -> None:
    if not isinstance(data, dict):
        raise ProjectError("Project root must be a JSON object.")
    if data.get("version") != 1:
        raise ProjectError("Project version must be 1.")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ProjectError("Project title is required.")
    preset = data.get("preset", "landscape")
    if preset not in PRESETS:
        raise ProjectError(f"Unknown preset: {preset}")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ProjectError("At least one scene is required.")
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ProjectError(f"Scene {index} must be an object.")
        kind = scene.get("type")
        if kind not in {"image", "video"}:
            raise ProjectError(f"Scene {index} type must be image or video.")
        asset = scene.get("src")
        if not isinstance(asset, str) or not asset.strip():
            raise ProjectError(f"Scene {index} requires src.")
        duration = scene.get("duration")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
            raise ProjectError(f"Scene {index} duration must be a positive number.")
        if project_dir is not None and not (project_dir / asset).is_file():
            raise ProjectError(f"Scene {index} asset does not exist: {asset}")
    audio = data.get("audio")
    if audio is not None:
        if not isinstance(audio, dict) or not isinstance(audio.get("src"), str):
            raise ProjectError("audio must be an object containing src.")
        if project_dir is not None and not (project_dir / audio["src"]).is_file():
            raise ProjectError(f"Audio asset does not exist: {audio['src']}")
