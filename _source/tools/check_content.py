"""Check release output against confirmed source text fingerprints."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json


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
    for route, expected in json.loads((base / "tools/source-hashes.json").read_text()).items():
        page = (base / "dist" / (route + ".html")).read_text()
        body = page.split("<!-- source:start -->")[1].split("<!-- source:end -->")[0]
        if fingerprint(body) != expected:
            raise SystemExit(f"Content mismatch: {route}")
        print(f"Verified original text: {route}")
