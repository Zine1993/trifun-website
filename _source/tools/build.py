"""Build the trifun static site using Python's standard library."""
import json
import re
import shutil
import tempfile
from html import escape
from pathlib import Path
from string import Template
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
SITE = json.loads((CONTENT / "site.json").read_text())
ORIGIN = "https://" + (ROOT / "CNAME").read_text().strip()
LAYOUT = Template((ROOT / "templates/layout.html").read_text())
LABELS = {
    "privacy": "Privacy policy",
    "terms": "Terms of use",
    "support": "Support",
    "delete-account": "Delete account",
}


def read_content(path):
    return path.read_text().replace("{{contact}}", escape(SITE["contact"]))


def link(url, label, style=""):
    return f'<a class="{style}" href="{escape(url)}">{label}</a>'


def load_projects():
    projects = []
    for slug in SITE["projects"]:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid project slug: {slug}")
        folder = CONTENT / "projects" / slug
        project = json.loads((folder / "project.json").read_text())
        if slug != project["slug"] or slug in [item["slug"] for item in projects]:
            raise ValueError(f"Conflicting project slug: {slug}")
        project["folder"] = folder
        projects.append(project)
    return projects


def page(out, filename, route, title, description, main):
    dest = out / filename
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(LAYOUT.substitute(
        title=escape(title), description=escape(description),
        main=main, canonical=escape(ORIGIN + route),
        robots='<meta name="robots" content="noindex">' if filename == "404.html" else "",
    ))


def visual(project):
    path = project["folder"] / "visual.html"
    return path.read_text() if path.is_file() else ""


def product_links(project, home=False):
    links = []
    badges = {
        "app-store": "app-store.svg",
        "google-play": "google-play.png",
        "amazon-appstore": "amazon-appstore.png",
    }
    for item in project.get("links", []):
        if home and item.get("detail_only"):
            continue
        label = item["label"]
        store = item.get("store")
        if store:
            image = f'<img src="/assets/{badges[store]}" alt="{escape(label)}">'
            links.append(link(item["url"], image, "store-badge " + store))
        else:
            links.append(link(item["url"], escape(label) + ' <span aria-hidden="true">↗</span>', "web-link"))
    return '<div class="product-links">' + " ".join(links) + "</div>"


def product_icon(project):
    if not project.get("icon"):
        return ""
    return f'<img class="product-icon" src="/assets/{escape(project["icon"])}" width="64" height="64" alt="">'


def card(project, featured=False):
    slug = project["slug"]
    name = escape(project["name"])
    category = escape(project.get("category", ""))
    details = link(f"/{slug}/", "Project details", "project-link")
    style = "feature" if featured else "work-card"
    return f'''<article class="{style}" id="{slug}"><div class="artwork">{visual(project)}</div>
    <div class="project-body"><div class="product-identity">{product_icon(project)}
    <div><p class="category">{category}</p><h2>{link(f"/{slug}/", name)}</h2></div></div>
    <p class="pitch">{escape(project.get("pitch", project["summary"]))}</p>
    {product_links(project, home=True)}{details}</div></article>'''


def project_nav(project, current=None):
    items = []
    slug = project["slug"]
    for kind in project["pages"]:
        label = LABELS[kind]
        if kind == current:
            label = f'<span aria-current="page">{label}</span>'
        else:
            label = link(f"/{slug}/{kind}", label)
        items.append(label)
    return '<nav class="project-nav" aria-label="Project documents">' + " ".join(items) + "</nav>" if items else ""


def render_project(out, project):
    slug = project["slug"]
    name = project["name"]
    base = f"/{slug}/"
    products = product_links(project)
    overview = (project["folder"] / "overview.html").read_text()
    home = link("/#projects", "← Projects", "back-link")
    main = f'''<main id="main" class="container detail-page">{home}
    <div class="detail-grid"><div><div class="product-identity">{product_icon(project)}<h1>{escape(name)}</h1></div>
    <p class="project-tagline">{escape(project["tagline"])}</p>
    <p class="project-description">{escape(project["summary"])}</p>{overview}
    {products}</div>{visual(project)}</div>
    {project_nav(project)}</main>'''
    page(out, slug + "/index.html", base, project.get("page_title", name + " · trifun"), project["summary"], main)
    for kind, source in project["pages"].items():
        label = LABELS[kind]
        body = read_content(project["folder"] / source)
        back = link(base, "← " + escape(name), "back-link")
        source_link = project.get("originals", {}).get(kind)
        original = link(source_link, "View on the product website", "text-link") if source_link else ""
        main = f'''<main id="main" class="container privacy-content">{back}
        <article class="document" lang="en"><!-- source:start -->{body}<!-- source:end --></article>
        {original}{project_nav(project, kind)}</main>'''
        page(out, f"{slug}/{kind}.html", base + kind, f"{name} · {label} · trifun", f"{name} · {label}", main)


def build(out):
    projects = load_projects()
    for name in ("CNAME", "styles.css", "site.js"):
        shutil.copy2(ROOT / name, out / name)
    assets = out / "assets"
    assets.mkdir()
    for name in SITE["assets"]:
        shutil.copy2(ROOT / "assets" / name, assets / name)
    for source in (ROOT / "legacy").iterdir():
        if source.suffix == ".html":
            (out / source.name).write_text(read_content(source))
        elif source.is_file():
            shutil.copy2(source, out / source.name)
    featured = next(p for p in projects if p["slug"] == SITE["featured"])
    home = Template((ROOT / "templates/home.html").read_text()).substitute(
        featured=card(featured, featured=True),
        cards="\n".join(card(p) for p in projects if p is not featured), contact=escape(SITE["contact"]),
    )
    page(out, "index.html", "/", "trifun · Independent Developer",
         "Games, interactive fiction and creative tools from trifun.", home)
    page(out, "privacy.html", "/privacy", "Website privacy · trifun",
         "Website privacy and email contact at trifun.", read_content(CONTENT / "website-privacy.html"))
    for project in projects:
        render_project(out, project)
    missing = "Page not found"
    back = link("/", "Return to trifun", "text-link")
    page(out, "404.html", "/404.html", "Page not found · trifun", "Page not found",
         f'<main class="container privacy-content" id="main"><h1>{missing}</h1>{back}</main>')
    # GitHub Pages serves .html documents at clean URLs. Also provide the full
    # document at its trailing-slash spelling, with the same canonical URL.
    documents = ["privacy"] + [
        f"{project['slug']}/{kind}" for project in projects for kind in project["pages"]
    ]
    for route in documents:
        alias = out / route / "index.html"
        alias.parent.mkdir(parents=True)
        shutil.copyfile(out / (route + ".html"), alias)

    routes = ["/"] + [f"/{project['slug']}/" for project in projects]
    routes.extend("/" + route for route in documents)
    # Opposite Go's standalone policy is its only current page.
    routes.append("/opposite-go-privacy.html")
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for route in routes:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = ORIGIN + route
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n")


if __name__ == "__main__":
    # Validate/render before replacing the previous local release.
    with tempfile.TemporaryDirectory(dir=ROOT) as stage:
        release = Path(stage) / "release"
        release.mkdir()
        build(release)
        dest = ROOT / "dist"
        if dest.exists():
            dest.rename(Path(stage) / "previous")
        release.rename(dest)
    print(f"Built {len(list(dest.rglob('*.html')))} HTML files in {dest}")
