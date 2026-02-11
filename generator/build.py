import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from ai_copy import generate_for_site

ROOT = Path(__file__).resolve().parent.parent
GEN_DIR = ROOT / "generator"
DIST_DIR = ROOT / "dist"

def build():
    env = Environment(loader=FileSystemLoader(str(GEN_DIR / "templates")))
    sites = json.loads((GEN_DIR / "sites.json").read_text())

    if DIST_DIR.exists():
        for p in DIST_DIR.rglob("*"):
            if p.is_file():
                p.unlink()

    for site in sites:
        site["ai"] = generate_for_site(site)

        slug = site["slug"]
        for page in ["index", "about", "contact", "privacy", "terms", "404"]:
            tpl = env.get_template(f"pages/{page}.html")
            html = tpl.render(**site)
            if page == "index":
                out = DIST_DIR / "sites" / slug / "index.html"
            else:
                out = DIST_DIR / "sites" / slug / page / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html, encoding="utf-8")

    print("Build complete.")

if __name__ == "__main__":
    build()
