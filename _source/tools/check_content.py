"""Check release output against confirmed source text fingerprints."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import re


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words = []

    def handle_data(self, data):
        self.words.extend(data.split())


def fingerprint(markup):
    parser = Text()
    parser.feed(markup)
    return sha256(" ".join(parser.words).encode()).hexdigest()


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    contact = json.loads((base / "content/site.json").read_text())["contact"]
    pages = sorted((base / "dist").rglob("*.html"))
    if not pages:
        raise SystemExit("Build the site before checking its pages")
    for page in pages:
        markup = page.read_text()
        emails = set(re.findall(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]+", markup))
        if emails - {contact} or "{{contact}}" in markup:
            raise SystemExit(f"Unexpected contact address or placeholder: {page}")
        if re.search(r"[\u3400-\u9fff]|data-(?:alt-)?zh=|lang=[\"']zh", markup):
            raise SystemExit(f"Unexpected Chinese content: {page}")
    print(f"Verified English pages and contact addresses in {len(pages)} HTML files")
    for route, expected in json.loads((base / "tools/source-hashes.json").read_text()).items():
        page = (base / "dist" / (route + ".html")).read_text()
        body = page.split("<!-- source:start -->")[1].split("<!-- source:end -->")[0]
        if fingerprint(body) != expected:
            raise SystemExit(f"Content mismatch: {route}")
        print(f"Verified original text: {route}")
