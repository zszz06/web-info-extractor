"""Extract page titles and ordered links."""

import argparse
import sys
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    title: str
    links: list[str]

    @property
    def count(self) -> int:
        return len(self.links)


def parse_html(html: str | bytes, base_url: str) -> PageInfo:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    links: dict[str, None] = {}
    for anchor in soup.find_all("a", href=True):
        href = str(anchor["href"]).strip()
        if not href or href.startswith("#"):
            continue
        try:
            absolute = urljoin(base_url, href)
            parts = urlsplit(absolute)
            if parts.scheme not in ("http", "https") or not parts.hostname:
                continue
            if any(char.isspace() for char in parts.netloc):
                continue
            # Accessing port validates its format and range.
            _ = parts.port
        except ValueError:
            continue
        links[absolute] = None
    return PageInfo(title, list(links))


class WebExtractor:
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout

    def extract(self, url: str) -> PageInfo:
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return parse_html(response.content, response.url)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    args = parser.parse_args()
    try:
        page = WebExtractor().extract(args.url)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        return 1
    print(f"Title: {page.title}")
    print(f"Links: {page.count}")
    for link in page.links:
        print(f"- {link}")
    return 0
