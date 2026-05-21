import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from pathlib import Path

START_URL = "https://docs.workato.com/en/workato-api"
OUT_DIR = Path("workato_api_docs")
OUT_DIR.mkdir(exist_ok=True)

seen = set()
queue = [START_URL]

def is_target(url):
    parsed = urlparse(url)
    return (
        parsed.netloc == "docs.workato.com"
        and parsed.path.startswith("/en/workato-api")
    )

while queue:
    url = queue.pop(0)
    if url in seen:
        continue

    seen.add(url)
    html = requests.get(url, timeout=20).text
    soup = BeautifulSoup(html, "html.parser")

    filename = urlparse(url).path.strip("/").replace("/", "__") or "index"
    (OUT_DIR / f"{filename}.html").write_text(html, encoding="utf-8")

    for a in soup.find_all("a", href=True):
        next_url = urljoin(url, a["href"]).split("#")[0]
        if is_target(next_url) and next_url not in seen:
            queue.append(next_url)

print(f"Downloaded {len(seen)} pages")
