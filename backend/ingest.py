"""data/ folder ki files database mein daalo.
Website bhi padhni ho (sirf permission ke baad):  python ingest.py --crawl
"""
import hashlib
import sys
import time
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from rag import collection, embed

SITE = "https://stockologysecurities.com/"
AGENT = "StockologyBotStarter"
MAX_PAGES = 25
DELAY = 2  # seconds


def chunks(text, size=600, overlap=100):
    text = " ".join(text.split())
    for i in range(0, len(text), size - overlap):
        yield text[i:i + size]


def local_files():
    folder = Path(__file__).parent / "data"
    for f in sorted(folder.glob("*")):
        if f.suffix.lower() in {".md", ".txt"}:
            yield f.name, f.read_text(encoding="utf-8")


def crawl():
    robots = RobotFileParser(urljoin(SITE, "/robots.txt"))
    robots.read()
    queue, seen, fetched = [SITE], {SITE}, 0
    while queue and fetched < MAX_PAGES:
        url = queue.pop(0)
        if not robots.can_fetch(AGENT, url):
            continue
        time.sleep(DELAY)
        fetched += 1
        try:
            r = requests.get(url, headers={"User-Agent": AGENT}, timeout=15)
            r.raise_for_status()
        except requests.RequestException as e:
            print("Skip:", url, e)
            continue
        if "text/html" not in r.headers.get("content-type", ""):
            continue
        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a", href=True):
            link = urldefrag(urljoin(url, a["href"]))[0]
            if urlparse(link).netloc == urlparse(SITE).netloc and link not in seen:
                seen.add(link)
                queue.append(link)
        for tag in soup(["script", "style", "nav", "footer", "noscript"]):
            tag.decompose()
        yield url, soup.get_text(" ")


def add(source, text):
    parts = list(chunks(text))
    if not parts:
        return
    collection().delete(where={"source": source})  # purana data hatao
    ids = [hashlib.sha1(f"{source}-{i}".encode()).hexdigest() for i in range(len(parts))]
    collection().add(ids=ids, documents=parts, embeddings=embed(parts),
                     metadatas=[{"source": source}] * len(parts))
    print(f"Added {len(parts)} chunks: {source}")


if __name__ == "__main__":
    for source, text in local_files():
        add(source, text)
    if "--crawl" in sys.argv:
        for source, text in crawl():
            add(source, text)
    print("Total chunks:", collection().count())
