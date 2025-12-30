import json
import time
import random
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from newspaper import Article

BASE_URL = "https://www.cnnindonesia.com"
START_URL = "https://www.cnnindonesia.com/nasional" 
MAX_PAGES = 5                                         
OUTPUT_FILE = "cnn.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

REQUEST_TIMEOUT = 15

def sleep_random(min_s=1.5, max_s=3.5):
    """Random delay to reduce blocking chance."""
    time.sleep(random.uniform(min_s, max_s))


def safe_get(url, retries=3):
    """GET request with retry and basic backoff."""
    for attempt in range(retries):
        try:
            res = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            if res.status_code == 200:
                return res.text
            else:
                print(f"[WARN] {res.status_code} on {url}")
        except Exception as e:
            print(f"[ERROR] Request failed ({attempt+1}/{retries}) on {url}: {e}")

        sleep_random(2, 5)

    return None


def is_valid_article_url(url: str) -> bool:
    """Check if URL belongs to cnnindonesia and looks like an article."""
    if not url:
        return False

    parsed = urlparse(url)
    if "cnnindonesia.com" not in parsed.netloc:
        return False

    return "/nasional/" in url or "/ekonomi/" in url or "/teknologi/" in url or "/olahraga/" in url or "/hiburan/" in url


def extract_article_links(index_html: str):
    """Extract article links from category/index page HTML."""
    soup = BeautifulSoup(index_html, "lxml")
    links = set()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        full_url = urljoin(BASE_URL, href)

        if is_valid_article_url(full_url):
            links.add(full_url)

    return list(links)


def get_next_page_url(index_html: str, current_url: str):
    """
    Attempt to find a 'next' pagination link on the index page.
    If not found, fallback to a simple pattern: ?page=X (works for some categories).
    """
    soup = BeautifulSoup(index_html, "lxml")

    rel_next = soup.find("a", rel=lambda x: x and "next" in x)
    if rel_next and rel_next.get("href"):
        return urljoin(BASE_URL, rel_next["href"])

    for a in soup.find_all("a", href=True):
        txt = a.get_text(strip=True).lower()
        if txt in ["next", "selanjutnya", "berikutnya"]:
            return urljoin(BASE_URL, a["href"])

    if "page=" in current_url:
        try:
            base, page_part = current_url.split("page=")
            page_num = int(page_part.split("&")[0])
            next_num = page_num + 1
            return f"{base}page={next_num}"
        except:
            return None
    else:
        joiner = "&" if "?" in current_url else "?"
        return f"{current_url}{joiner}page=2"


def parse_article_with_newspaper(url: str):
    """Extract article details using newspaper3k."""
    try:
        art = Article(url, language="id")
        art.download()
        art.parse()
        art.nlp()

        data = {
            "url": url,
            "title": art.title,
            "authors": art.authors,
            "publish_date": art.publish_date.isoformat() if art.publish_date else None,
            "text": art.text,
            "summary": art.summary,
            "keywords": art.keywords,
        }

        # basic quality filter
        if not data["title"] or len(data["text"]) < 100:
            return None

        return data

    except Exception as e:
        print(f"[ERROR] Failed parsing article {url}: {e}")
        return None


# =========================
# Main
# =========================
def main():
    print("=== CNN Indonesia News Scraper ===")
    print(f"Start URL : {START_URL}")
    print(f"Max Pages : {MAX_PAGES}\n")

    current_url = START_URL
    all_article_links = set()
    articles_data = []

    # 1) Crawl index pages & collect links
    for page in range(1, MAX_PAGES + 1):
        print(f"[INFO] Crawling index page {page}: {current_url}")
        html = safe_get(current_url)
        if not html:
            print("[WARN] Failed to fetch index page, stopping.")
            break

        links = extract_article_links(html)
        print(f"[INFO] Found {len(links)} potential article links")

        for link in links:
            all_article_links.add(link)

        next_url = get_next_page_url(html, current_url)
        if not next_url or next_url == current_url:
            print("[INFO] No next page found. Stopping pagination.")
            break

        current_url = next_url
        sleep_random()

    print(f"\n[INFO] Total unique article links collected: {len(all_article_links)}\n")

    # 2) Extract detail from each article
    for idx, url in enumerate(sorted(all_article_links), start=1):
        print(f"[INFO] ({idx}/{len(all_article_links)}) Extracting: {url}")

        data = parse_article_with_newspaper(url)
        if data:
            articles_data.append(data)

        sleep_random(1.0, 2.5)

    # 3) Save to JSON
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(articles_data, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Done. Extracted {len(articles_data)} articles.")
    print(f"💾 Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()