"""
scraper.py – Scrapes Debales AI website pages and saves text to data/debales_kb.txt
Run this ONCE before starting the chatbot: python scraper.py
"""

import requests
from bs4 import BeautifulSoup
import os
import time

# Pages to scrape from Debales AI
URLS = [
    "https://debales.ai",
    "https://debales.ai/blog",
    "https://debales.ai/integrations",
    "https://debales.ai/product",
    "https://debales.ai/pricing",
    "https://debales.ai/about",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "data", "debales_kb.txt")


def scrape_page(url: str) -> str:
    """Fetch a URL and return its visible text content."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # Remove script / style tags – we only want readable text
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        # Collapse excessive blank lines
        lines = [ln for ln in text.splitlines() if ln.strip()]
        return "\n".join(lines)
    except Exception as exc:
        print(f"  [WARN] Could not scrape {url}: {exc}")
        return ""


def build_knowledge_base():
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    all_text = []

    for url in URLS:
        print(f"Scraping: {url}")
        text = scrape_page(url)
        if text:
            all_text.append(f"\n\n=== SOURCE: {url} ===\n\n{text}")
        time.sleep(1)  # be polite to the server

    if not all_text:
        # Fallback: write a minimal description so the RAG still works
        print("[WARN] No pages scraped – using built-in fallback description.")
        all_text.append(
            "Debales AI is a company that builds AI-powered sales and customer engagement tools. "
            "Their products include AI chatbots, sales automation, CRM integrations, and analytics "
            "dashboards designed to help businesses convert leads and grow revenue."
        )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(all_text))

    print(f"\n✅ Knowledge base saved to: {OUTPUT_FILE}")
    print(f"   Total characters: {sum(len(t) for t in all_text):,}")


if __name__ == "__main__":
    build_knowledge_base()
