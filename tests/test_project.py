import pytest

from haidat_video.project import ProjectError, validate_project
from haidat_video.planner import build_plan


def sample():
    return {
        "version": 1,
        "title": "Test",
        "preset": "vertical",
        "scenes": [{"type": "image", "src": "a.jpg", "duration": 2}],
    }


def test_valid_manifest_and_plan():
    project = sample()
    validate_project(project)
    plan = build_plan(project)
    assert (plan["width"], plan["height"]) == (1080, 1920)
    assert plan["duration"] == 2
    assert plan["scenes"][0]["start"] == 0


def test_rejects_empty_scenes():
    project = sample()
    project["scenes"] = []
    with pytest.raises(ProjectError):
        validate_project(project)


def test_rejects_unknown_preset():
    project = sample()
    project["preset"] = "cinema"
    with pytest.raises(ProjectError):
        validate_project(project)


def test_rejects_non_positive_duration():
    project = sample()
    project["scenes"][0]["duration"] = 0
    with pytest.raises(ProjectError):
        validate_project(project)
