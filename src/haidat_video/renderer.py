"""FFmpeg command construction and execution."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any


class RenderError(RuntimeError):
    """Raised when FFmpeg cannot render the requested project."""


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def build_ffmpeg_command(plan: dict[str, Any], project_dir: str | Path, output: str | Path) -> list[str]:
    if not ffmpeg_available():
        raise RenderError("FFmpeg was not found on PATH. Install FFmpeg and retry.")
    root = Path(project_dir)
    output_path = Path(output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scenes = plan["scenes"]
    args = ["ffmpeg", "-y"]
    for scene in scenes:
        args.extend(["-loop", "1"] if scene["type"] == "image" else [])
        args.extend(["-t", str(scene["duration"]), "-i", str((root / scene["src"]).resolve())])
    audio = plan.get("audio")
    if audio:
        args.extend(["-i", str((root / audio["src"]).resolve())])

    filters = []
    labels = []
    for index, scene in enumerate(scenes):
        label = f"v{index}"
        filters.append(
            f"[{index}:v]scale={plan['width']}:{plan['height']}:"
            f"force_original_aspect_ratio=decrease,pad={plan['width']}:{plan['height']}:"
            f"(ow-iw)/2:(oh-ih)/2,setsar=1,fps={plan['fps']},"
            f"format=yuv420p,setpts=PTS-STARTPTS[{label}]"
        )
        labels.append(f"[{label}]")
    concat_inputs = "".join(labels)
    filters.append(f"{concat_inputs}concat=n={len(scenes)}:v=1:a=0[vout]")
    args.extend(["-filter_complex", ";".join(filters), "-map", "[vout]"])
    if audio:
        audio_index = len(scenes)
        filters_audio = f"[{audio_index}:a]atrim=duration={plan['duration']},asetpts=PTS-STARTPTS[aout]"
        args[args.index("-filter_complex") + 1] += ";" + filters_audio
        args.extend(["-map", "[aout]", "-shortest"])
    args.extend([
        "-t", str(plan["duration"]), "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output_path),
    ])
    return args


def render(plan: dict[str, Any], project_dir: str | Path, output: str | Path) -> Path:
    command = build_ffmpeg_command(plan, project_dir, output)
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        raise RenderError(f"FFmpeg exited with status {exc.returncode}.") from exc
    return Path(output).expanduser().resolve()
