"""Start a project from the template.

    python scripts/new_project.py park-access "Who can walk to a park?"
"""
import datetime
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = {".md", ".yaml", ".html", ".py"}


def create(slug, title, root=ROOT):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit("Use lowercase letters, digits and hyphens for the slug, for example park-access.")
    folders = [p.name for p in (root / "projects").iterdir() if re.match(r"\d\d-", p.name)]
    if any(f[3:] == slug for f in folders):
        sys.exit(f"A project named {slug} already exists.")
    number = max((int(f[:2]) for f in folders), default=0) + 1
    target = root / "projects" / f"{number:02d}-{slug}"
    shutil.copytree(root / "template", target, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "interim"))
    for f in target.rglob("*"):
        if f.suffix in TEXT:
            name = title
            if f.suffix == ".html":
                name = title.replace("&", "&amp;").replace("<", "&lt;")
            elif f.name == "project.yaml":
                name = "'" + title.replace("'", "''") + "'"
            s = f.read_text(encoding="utf8")
            f.write_text(s.replace("__TITLE__", name).replace("__SLUG__", slug)
                         .replace("__DATE__", str(datetime.date.today())), encoding="utf8")
    return target


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    path = create(*sys.argv[1:])
    print(f"Created {path.relative_to(ROOT)}\nNext: cd {path.relative_to(ROOT)} && python -m pipeline")
