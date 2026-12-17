#!/usr/bin/env python3
"""Connectivity and structure probe for public Israeli EPG fallback sources.

This script is diagnostic only: it does not modify guide.xml.
"""
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Accept-Language": "he,en;q=0.9,ru;q=0.8",
}
TIME_RANGE = re.compile(r"(?<!\\d)([01]?\\d|2[0-3]):[0-5]\\d\\s*[–—-]\\s*([01]?\\d|2[0-3]):[0-5]\\d")

def probe(label, url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        print(f"\\n[{label}] status={r.status_code} bytes={len(r.content)} url={r.url}")
        if r.status_code != 200:
            print((r.text or "")[:300])
            return
        soup = BeautifulSoup(r.text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else "(no title)"
        matches = []
        for el in soup.find_all(["li", "tr", "article", "div"]):
            txt = el.get_text(" ", strip=True)
            if TIME_RANGE.search(txt) and len(txt) < 1200:
                matches.append(txt)
        # Also count time ranges in the complete HTML in case the page uses a different container.
        raw_count = len(TIME_RANGE.findall(r.text))
        print(f"title={title!r} html_time_ranges={raw_count} candidate_blocks={len(matches)}")
        for item in matches[:5]:
            print("  " + item[:240])
        if label == "Filmtheque YES directory":
            links = []
            for a in soup.find_all("a", href=True):
                href = urljoin(url, a["href"])
                if "/he/guide/channel/" in href:
                    name = a.get_text(" ", strip=True)
                    if name:
                        links.append((name, href))
            unique = list(dict.fromkeys(links))
            print(f"channel_links={len(unique)}")
            for name, href in unique[:15]:
                print(f"  {name[:100]} -> {href}")
    except Exception as e:
        print(f"\\n[{label}] ERROR: {type(e).__name__}: {e}")

if __name__ == "__main__":
    probe("Filmtheque channel 9", "https://www.filmtheque.com/he/guide/channel/%D7%A2%D7%A8%D7%95%D7%A5-9-il")
    probe("Filmtheque YES directory", "https://www.filmtheque.com/he/guide/provider/yes")
    probe("YES public guide page", "https://www.yes.co.il/content/tv/broadcast/")
    probe("9TV official guide", "https://www.9tv.co.il/BroadcastSchedule")
