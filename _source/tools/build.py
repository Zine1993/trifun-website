"""Build the trifun static site using Python's standard library."""
import json
import re
import shutil
import tempfile
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
SITE = json.loads((CONTENT / "site.json").read_text())
ORIGIN = "https://" + (ROOT / "CNAME").read_text().strip()
LAYOUT = Template((ROOT / "templates/layout.html").read_text())
LABELS = {
    "privacy": ("Privacy policy", "隐私政策"),
    "terms": ("Terms of use", "用户协议"),
    "support": ("Support", "支持"),
    "delete-account": ("Delete account", "删除账号"),
}


def bilingual(en, zh):
    return f'<span data-en="{escape(en)}" data-zh="{escape(zh)}">{escape(en)}</span>'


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


def page(out, filename, route, title, title_zh, description, main):
    dest = out / filename
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(LAYOUT.substitute(
        title=escape(title), title_zh=escape(title_zh), description=escape(description),
        main=main, canonical=escape(ORIGIN + route),
        robots='<meta name="robots" content="noindex">' if filename == "404.html" else "",
    ))


def visual(project):
    path = project["folder"] / "visual.html"
    return path.read_text() if path.is_file() else ""


def product_links(project, home=False):
    links = []
    badges = {"app-store": "app-store.svg", "google-play": "google-play.png"}
    for item in project.get("links", []):
        if home and item.get("detail_only"):
            continue
        label = item["label"]
        store = item.get("store")
        if store:
            image = (f'<img src="/assets/{badges[store]}" alt="{escape(label["en"])}" '
                     f'data-alt-en="{escape(label["en"])}" data-alt-zh="{escape(label["zh"])}">')
            links.append(link(item["url"], image, "store-badge " + store))
        else:
            links.append(link(item["url"], bilingual(**label) + ' <span aria-hidden="true">↗</span>', "web-link"))
    return '<div class="product-links">' + " ".join(links) + "</div>"


def product_icon(project):
    if not project.get("icon"):
        return ""
    return f'<img class="product-icon" src="/assets/{escape(project["icon"])}" width="64" height="64" alt="">'


def card(project, featured=False):
    slug = project["slug"]
    name = escape(project["name"])
    category = bilingual(**project["category"]) if project.get("category") else ""
    details = link(f"/{slug}/", bilingual("Project details", "查看项目") + ' <span aria-hidden="true">→</span>', "project-link")
    style = "feature" if featured else "work-card"
    return f'''<article class="{style}" id="{slug}"><div class="artwork">{visual(project)}</div>
    <div class="project-body"><div class="product-identity">{product_icon(project)}
    <div><p class="category">{category}</p><h2>{link(f"/{slug}/", name)}</h2></div></div>
    <p class="pitch">{bilingual(**project.get("pitch", project["summary"]))}</p>
    {product_links(project, home=True)}{details}</div></article>'''


def project_nav(project, current=None):
    items = []
    slug = project["slug"]
    for kind in project["pages"]:
        label = bilingual(*LABELS[kind])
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
    home = link("/#projects", bilingual("← Projects", "← 项目"), "back-link")
    main = f'''<main id="main" class="container detail-page">{home}
    <div class="detail-grid"><div><div class="product-identity">{product_icon(project)}<h1>{escape(name)}</h1></div>
    <p class="project-tagline">{bilingual(**project["tagline"])}</p>
    <p class="project-description">{bilingual(**project["summary"])}</p>{overview}
    {products}</div>{visual(project)}</div>
    {project_nav(project)}</main>'''
    page(out, slug + "/index.html", base, name + " · trifun", name + " · trifun", project["summary"]["en"], main)
    for kind, source in project["pages"].items():
        en, zh = LABELS[kind]
        body = (project["folder"] / source).read_text()
        back = link(base, "← " + escape(name), "back-link")
        if kind == "support" and project.get("support_email"):
            address = project["support_email"]
            body = f'<h1>{bilingual(en, zh)}</h1>{body}<p>{link("mailto:" + address, escape(address))}</p>'
        source_link = project.get("originals", {}).get(kind)
        original = link(source_link, bilingual("View on the product website", "在产品官网查看"), "text-link") if source_link else ""
        main = f'''<main id="main" class="container privacy-content">{back}
        <article class="document" lang="en"><!-- source:start -->{body}<!-- source:end --></article>
        {original}{project_nav(project, kind)}</main>'''
        page(out, f"{slug}/{kind}.html", base + kind, f"{name} · {en} · trifun", f"{name} · {zh} · trifun", f"{name} · {en}", main)


def build(out):
    projects = load_projects()
    for name in ("CNAME", "styles.css", "site.js"):
        shutil.copy2(ROOT / name, out / name)
    assets = out / "assets"
    assets.mkdir()
    for name in SITE["assets"]:
        shutil.copy2(ROOT / "assets" / name, assets / name)
    for source in (ROOT / "legacy").iterdir():
        if source.is_file():
            shutil.copy2(source, out / source.name)
    featured = next(p for p in projects if p["slug"] == SITE["featured"])
    home = Template((ROOT / "templates/home.html").read_text()).substitute(
        featured=card(featured, featured=True),
        cards="\n".join(card(p) for p in projects if p is not featured), contact=escape(SITE["contact"]),
    )
    page(out, "index.html", "/", "trifun · Independent development studio", "trifun · 独立开发工作室",
         "Games, interactive fiction and creative tools from trifun.", home)
    page(out, "privacy.html", "/privacy", "Website privacy · trifun", "网站隐私说明 · trifun",
         "Website privacy and email contact at trifun.", (CONTENT / "website-privacy.html").read_text())
    for project in projects:
        render_project(out, project)
    missing = bilingual("Page not found", "未找到页面")
    back = link("/", bilingual("Return to trifun", "返回 trifun 首页"), "text-link")
    page(out, "404.html", "/404.html", "Page not found · trifun", "未找到页面 · trifun", "Page not found",
         f'<main class="container privacy-content" id="main"><h1>{missing}</h1>{back}</main>')
    # GitHub Pages serves .html documents at clean URLs. Also provide the full
    # document at its trailing-slash spelling, with the same canonical URL.
    for route in ["privacy"] + [
        f"{project['slug']}/{kind}" for project in projects for kind in project["pages"]
    ]:
        alias = out / route / "index.html"
        alias.parent.mkdir(parents=True)
        shutil.copyfile(out / (route + ".html"), alias)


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
