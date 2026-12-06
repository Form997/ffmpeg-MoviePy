"""Command-line interface."""
from __future__ import annotations

import argparse
import json
import shutil
import sys

from .planner import build_plan
from .project import ProjectError, load_project
from .renderer import RenderError, render
from .moviepy_adapter import render_with_moviepy


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="haidat-video", description="HAI ĐẤT VIDEO ENGINE")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check local media-tool availability")
    for name in ("validate", "plan", "render"):
        command = sub.add_parser(name)
        command.add_argument("project", help="Path to project JSON")
        if name == "render":
            command.add_argument("--output", default="output/video.mp4")
            command.add_argument("--engine", choices=("ffmpeg", "moviepy"), default="ffmpeg")
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            print(json.dumps({
                "python": sys.version.split()[0],
                "ffmpeg": shutil.which("ffmpeg") or None,
                "ffprobe": shutil.which("ffprobe") or None,
            }, indent=2))
            return 0
        project = load_project(args.project)
        plan = build_plan(project)
        if args.command == "validate":
            print("Project is valid.")
        elif args.command == "plan":
            print(json.dumps(plan, indent=2, ensure_ascii=False))
        else:
            if args.engine == "moviepy":
                result = render_with_moviepy(plan, project["_project_dir"], args.output)
            else:
                result = render(plan, project["_project_dir"], args.output)
            print(f"Rendered: {result}")
        return 0
    except (ProjectError, RenderError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
