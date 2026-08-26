"""Sanity checks for the release pipeline configuration."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_release_workflow_present():
    text = (ROOT / ".github" / "workflows" / "release.yml").read_text()
    assert "tags:" in text
    assert "build-push-action" in text  # publishes an image
    assert "action-gh-release" in text  # creates a GitHub release


def test_changelog_present():
    assert (ROOT / "CHANGELOG.md").is_file()


def test_pyproject_ships_templates_and_static():
    text = (ROOT / "pyproject.toml").read_text()
    assert "[tool.setuptools.package-data]" in text
    assert "web/templates" in text
    assert "web/static" in text


def test_project_has_console_entry_point():
    text = (ROOT / "pyproject.toml").read_text()
    assert "[project.scripts]" in text
    assert "app.cli:main" in text
