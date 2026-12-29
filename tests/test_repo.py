"""Checks on the repo itself. Each project has its own tests in projects/*/tests."""
import re
import shutil
import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import new_project  # noqa: E402


@pytest.fixture
def repo(tmp_path):
    for d in ("projects", "shared", "gallery", "template"):
        shutil.copytree(ROOT / d, tmp_path / d, ignore=shutil.ignore_patterns("interim", "__pycache__"))
    return tmp_path


def test_build_has_every_local_file(repo):
    projects = build_site.build(repo)
    assert projects
    for page in (repo / "dist").rglob("index.html"):
        for link in re.findall(r'(?:src|href)="([^"#:]+)"', page.read_text(encoding="utf8")):
            target = page.parent / link
            assert target.exists(), f"{page.relative_to(repo)} links to missing {link}"


def test_new_project_runs_and_stays_a_draft(repo):
    title = "Who's near <a> park & why: a test?"
    path = new_project.create("park-access", title, repo)
    subprocess.run([sys.executable, "-m", "pipeline"], cwd=path, check=True)
    subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=path, check=True)
    assert "park-access" not in [p["slug"] for p in build_site.build(repo)]
    drafts = {p["slug"]: p for p in build_site.build(repo, drafts=True)}
    assert drafts["park-access"]["title"] == title


def test_bad_project_is_reported(repo):
    f = next(f for f in (repo / "projects").glob("*/project.yaml") if "status: published" in f.read_text(encoding="utf8"))
    f.write_text(f.read_text(encoding="utf8").replace("status: published", "status: done"), encoding="utf8")
    with pytest.raises(SystemExit, match="status must be"):
        build_site.build(repo)
