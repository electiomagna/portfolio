from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent.parent
GENERATED_DIR = ROOT / "_generated"
ROUTES_DIR = GENERATED_DIR / "routes"
INCLUDES_DIR = GENERATED_DIR / "includes"


def slugify(value):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value.lower())).strip("-")


def write_route(source, route, label):
    target = ROOT / route / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    html = (ROOT / source).read_text(encoding="utf-8")
    html = html.replace(
        "<!DOCTYPE html>",
        f"<!DOCTYPE html>\n<!-- Generated from {source}; update with scripts/generate-routes.py. Route: /{route}/ -->",
        1,
    )
    target.write_text(html, encoding="utf-8")
    print(f"Generated /{route}/ ({label})")

    wrapper_name = "route-" + route.replace("/", "-") + ".html"
    wrapper = ROUTES_DIR / wrapper_name
    template_name = "home-page-template.html" if source == "index.html" else "project-page-template.html"
    wrapper.write_text(
        f"---\npermalink: /{route}\n---\n{{% include {template_name} %}}\n",
        encoding="utf-8",
    )
    print(f"Configured Jekyll permalink /{route} (_routes/{wrapper_name})")


ROUTES_DIR.mkdir(exist_ok=True)
INCLUDES_DIR.mkdir(exist_ok=True)

for old_route in ROOT.glob("route-*.html"):
    old_route.unlink()
for old_route in ROUTES_DIR.glob("route-*.html"):
    old_route.unlink()

(INCLUDES_DIR / "home-page-template.html").write_text(
    (ROOT / "index.html").read_text(encoding="utf-8"),
    encoding="utf-8",
)
(INCLUDES_DIR / "project-page-template.html").write_text(
    (ROOT / "project-page.html").read_text(encoding="utf-8"),
    encoding="utf-8",
)

for section in ("about", "projects", "contact"):
    write_route("index.html", section, f"section {section}")

project_data = (ROOT / "projects-data.js").read_text(encoding="utf-8")
project_ids = re.findall(r'\bid:\s*["\']([^"\']+)["\']', project_data)
for project_id in project_ids:
    write_route("project-page.html", f"project/{slugify(project_id)}", project_id)
