import json
import os
import sys
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests
import urllib3
from bs4 import BeautifulSoup

SOURCE_URL = "https://pcampus.edu.np/category/general-notices/"
OUTPUT_DIR = "public"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "notices.json")

# TEMPORARY workaround for the campus site's reported expired certificate.
# Remove verify=False after campus IT renews the certificate.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PulchowkNoticeBot/1.0)"
}


def scrape():
    print(f"Fetching: {SOURCE_URL}")

    response = requests.get(
        SOURCE_URL,
        headers=HEADERS,
        timeout=30,
        verify=False,
    )
    print("HTTP status:", response.status_code)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    notices = []

    for article in soup.select("article"):
        heading = article.select_one("h1, h2, h3")
        if not heading:
            continue

        anchor = heading.find("a", href=True)
        if not anchor:
            continue

        title = heading.get_text(" ", strip=True)
        notice_url = urljoin(response.url, anchor["href"])

        time_tag = article.select_one("time")
        date = ""
        if time_tag:
            date = (
                time_tag.get("datetime")
                or time_tag.get_text(" ", strip=True)
            )

        pdfs = []
        for link in article.select("a[href]"):
            href = link.get("href", "")
            if ".pdf" in href.lower():
                pdf_url = urljoin(response.url, href)
                if pdf_url not in pdfs:
                    pdfs.append(pdf_url)

        notices.append({
            "title": title,
            "date": date,
            "url": notice_url,
            "pdfs": pdfs,
        })

    # Remove duplicate notices while preserving order.
    unique = []
    seen = set()
    for notice in notices:
        key = notice["url"] or notice["title"]
        if key not in seen:
            seen.add(key)
            unique.append(notice)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    result = {
        "success": True,
        "source": SOURCE_URL,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(unique),
        "notices": unique,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)

    print(f"Saved {len(unique)} notices to {OUTPUT_FILE}")

    if not unique:
        print(
            "WARNING: No notices matched the current HTML selectors. "
            "Inspect the site's HTML and adjust the selectors."
        )


if __name__ == "__main__":
    try:
        scrape()
    except Exception as exc:
        print(f"Scraping failed: {exc}", file=sys.stderr)
        raise
