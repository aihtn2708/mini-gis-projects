"""Collect every project into dist/, ready to publish.

    python scripts/build_site.py            build, and refresh the project table in README.md
    python scripts/build_site.py --serve    build with drafts, then preview at http://localhost:8000
"""
import datetime
import html
import re
import shutil
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
NEEDED = ("title", "slug", "summary", "area", "date", "status", "tags", "colour", "thumbnail", "thumbnail_alt", "sources")
MAX_MB = 25                      # largest file Cloudflare Pages accepts
RESERVED = {"shared", "assets"}


def load_projects(root=ROOT):
    """Read and check every project.yaml. Problems are reported together."""
    projects, problems, slugs = [], [], {}
    for f in sorted((root / "projects").glob("*/project.yaml")):
        p, where = yaml.safe_load(f.read_text(encoding="utf8")) or {}, f.parent.name
        missing = [k for k in NEEDED if not p.get(k)]
        if missing:
            problems.append(f"{where}: project.yaml needs {', '.join(missing)}")
            continue
        p["dir"] = f.parent
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(p["slug"])) or p["slug"] in RESERVED:
            problems.append(f"{where}: slug '{p['slug']}' can't be used as a web address")
        if p["slug"] in slugs:
            problems.append(f"{where}: slug already used by {slugs[p['slug']]}")
        slugs[p["slug"]] = where
        if p["status"] not in ("draft", "published"):
            problems.append(f"{where}: status must be draft or published")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(p["colour"])):
            problems.append(f"{where}: colour must look like \"#4a0010\", with quotes")
        if not isinstance(p["date"], datetime.date):
            problems.append(f"{where}: date must look like 2026-12-26")
        files = ["site/index.html", *(p.get("downloads") or [])] + ([p["thumbnail"]] if p["status"] == "published" else [])
        problems += [f"{where}: {x} is missing" for x in files if not (f.parent / x).is_file()]
        projects.append(p)
    if problems:
        sys.exit("Fix these first:\n- " + "\n- ".join(problems))
    return sorted(projects, key=lambda p: (p["date"], p["dir"].name), reverse=True)


def band(p):
    e = lambda v: html.escape(str(v))
    credits = ", ".join(f'<a href="{e(s["url"])}">{e(s["name"])}</a> ({e(s["licence"])})' for s in p["sources"])
    extra = f", in {p['language']}" if p.get("language", "English") != "English" else ""
    has_image = (p["dir"] / p["thumbnail"]).is_file()          # drafts may not have one yet
    image = f'<img src="{p["slug"]}/{e(Path(p["thumbnail"]).name)}" alt="{e(p["thumbnail_alt"])}">' if has_image else ""
    draft = "<p>Draft, shown only in this preview.</p>" if p["status"] == "draft" else ""
    return f"""<article style="background:{p['colour']}"><a class="pic" href="{p['slug']}/" tabindex="-1">{image}</a>
<div>{draft}<h2><a href="{p['slug']}/">{e(p['title'])}</a></h2><p>{e(p['summary'])}</p>
<p class="open"><a href="{p['slug']}/">Open the map{e(extra)}</a></p>
<dl><dt>Area</dt><dd>{e(p['area'])}</dd><dt>Topics</dt><dd>{e(', '.join(p['tags']))}</dd><dt>Updated</dt><dd>{p['date']:%d %B %Y}</dd>\
<dt>Data</dt><dd>{credits}</dd></dl></div></article>"""


def build(root=ROOT, drafts=False):
    projects = [p for p in load_projects(root) if drafts or p["status"] == "published"]
    dist = root / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(root / "shared/web", dist / "shared")
    for p in projects:
        out = dist / p["slug"]
        shutil.copytree(p["dir"] / "site", out, ignore=shutil.ignore_patterns(".gitkeep"))
        if (p["dir"] / p["thumbnail"]).is_file():
            shutil.copy(p["dir"] / p["thumbnail"], out)
        for f in p.get("downloads") or []:
            (out / "downloads").mkdir(exist_ok=True)
            shutil.copy(p["dir"] / f, out / "downloads")
    page = (root / "gallery/index.html").read_text(encoding="utf8")
    (dist / "index.html").write_text(page.replace("<!-- projects -->", "\n".join(map(band, projects))), encoding="utf8")
    big = [f"{f.relative_to(dist)} ({f.stat().st_size / 1e6:.0f} MB)" for f in dist.rglob("*")
           if f.is_file() and f.stat().st_size > MAX_MB * 2 ** 20]
    if big:
        sys.exit(f"Too large to publish (limit {MAX_MB} MB per file): " + ", ".join(big))
    return projects


def refresh_readme(projects, root=ROOT):
    rows = ["| | Project | Area | Topics |", "|---|---|---|---|"]
    for p in projects:
        d = p["dir"].relative_to(root).as_posix()
        rows.append(f"| <img src=\"{d}/{p['thumbnail']}\" width=\"220\" alt=\"\"> | **[{p['title']}]({d})**<br>{p['summary']} "
                    f"| {p['area']} | {', '.join(p['tags'])} |")
    f = root / "README.md"
    s = f.read_text(encoding="utf8")
    new = re.sub(r"(<!-- projects:start -->\n).*?(<!-- projects:end -->)", lambda m: m[1] + "\n".join(rows) + "\n" + m[2],
                 s, flags=re.S)
    if new != s:
        f.write_text(new, encoding="utf8")


if __name__ == "__main__":
    serve = "--serve" in sys.argv
    done = build(drafts=serve)
    refresh_readme([p for p in done if p["status"] == "published"])
    size = sum(f.stat().st_size for f in (ROOT / "dist").rglob("*") if f.is_file()) / 1e6
    print(f"dist/ has {len(done)} project{'s' * (len(done) != 1)}, {size:.1f} MB", flush=True)
    if serve:
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        print("Preview at http://localhost:8000, stop with Ctrl+C", flush=True)
        try:
            ThreadingHTTPServer(("127.0.0.1", 8000), partial(SimpleHTTPRequestHandler, directory=ROOT / "dist")).serve_forever()
        except KeyboardInterrupt:
            pass
