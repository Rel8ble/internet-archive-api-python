"""Internet Archive (archive.org) search in Python via the Internet Archive Scraper actor on Apify.

1. Finds the most-downloaded texts on a topic and writes them to books.csv
   with direct PDF/EPUB download links.
2. Looks up one item by URL and prints its MP3 files.

Usage:
    pip install -r requirements.txt
    export APIFY_TOKEN=<YOUR_APIFY_TOKEN>   (Windows: set APIFY_TOKEN=...)
    python example.py "moby dick"
"""
import csv
import os
import sys

from apify_client import ApifyClient

ACTOR = "rel8ble/internet-archive-scraper"
client = ApifyClient(os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>"))

topic = sys.argv[1] if len(sys.argv) > 1 else "moby dick"

# 1) Top texts for a topic, sorted by all-time downloads, with PDF/EPUB links
run = client.actor(ACTOR).call(run_input={
    "queries": [topic],
    "mediaTypes": ["texts"],
    "sortBy": "downloads",
    "maxResults": 25,
    "includeFiles": True,
    "fileFormats": ["pdf", "epub"],
})

FIELDS = ["title", "creator", "year", "downloads", "downloads_last_month",
          "license", "pages", "pdf", "epub", "url"]
rows = []
for it in client.dataset(run["defaultDatasetId"]).iterate_items():
    files = it.get("files") or []
    pdf = next((f["url"] for f in files if f["name"].lower().endswith(".pdf")), "")
    epub = next((f["url"] for f in files if f["name"].lower().endswith(".epub")), "")
    rows.append({
        "title": it.get("title"),
        "creator": it.get("creator"),
        "year": it.get("year"),
        "downloads": it.get("downloads") or 0,
        "downloads_last_month": it.get("downloadsLastMonth"),
        "license": it.get("licenseUrl") or "",
        "pages": it.get("pageCount"),
        "pdf": pdf,
        "epub": epub,
        "url": it.get("url"),
    })

with open("books.csv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)

print(f"{len(rows)} items for '{topic}' -> books.csv")
for r in rows[:5]:
    print(f"  {r['downloads']:>9,}  {r['year'] or '----'}  {(r['title'] or '')[:60]}")

# 2) Direct lookup by URL: list the MP3s in NASA's Apollo 11 audio archive
run = client.actor(ACTOR).call(run_input={
    "identifiers": ["https://archive.org/details/Apollo11Audio"],
    "includeFiles": True,
    "fileFormats": ["mp3"],
})
for it in client.dataset(run["defaultDatasetId"]).iterate_items():
    mp3s = it.get("files") or []
    hours = sum(f.get("lengthSeconds") or 0 for f in mp3s) / 3600
    print(f"\n{it['title']}: {len(mp3s)} MP3 files, {hours:.1f} hours of audio")
    for f in mp3s[:3]:
        print("  ", f["url"])
