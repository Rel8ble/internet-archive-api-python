# Internet Archive API in Python: search archive.org books, movies, audio and software, get metadata and PDF/EPUB/MP3 download links

A short tutorial for searching **archive.org (the Internet Archive)** from Python with the [Internet Archive Scraper](https://apify.com/rel8ble/internet-archive-scraper) actor on Apify. Search by keyword or advanced query (`creator:"Mark Twain"`, `subject:jazz`), filter by media type, collection, year and language, sort by downloads or rating, and get every item's title, creator, date, subjects, collections, license, download counts, ratings and, optionally, direct download URLs for each PDF, EPUB, MP3 or MP4 file. Useful for public-domain reading lists, openly licensed media for videos and podcasts, AI training datasets, research and bulk-download pipelines.

> Disclosure: I built this actor; it's a paid tool on Apify ($1.00 per 1,000 results). The code in this repo is MIT-licensed.

## How it works

The actor calls archive.org's own public search and metadata APIs over plain HTTP: no headless browser, no login, no proxy. A 100-item search finishes in a few seconds. With `includeFiles` on, it makes one extra metadata request per item to list every file with format, size, MD5 and download URL.

## Quick start (Python)

```bash
pip install "apify-client>=3"
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

run = client.actor("rel8ble/internet-archive-scraper").call(run_input={
    "queries": ["moby dick"],
    "mediaTypes": ["texts"],
    "sortBy": "downloads",
    "maxResults": 20,
    "includeFiles": True,
    "fileFormats": ["pdf", "epub"],
})

for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item["downloads"], item["year"], item["title"])
    for f in item.get("files", []):
        print("   ", f["format"], f["url"])
```

Get your token at https://console.apify.com/settings/integrations.

## Full example

[`example.py`](example.py) does two things:

1. Finds the most-downloaded texts on a topic and writes `books.csv` (title, creator, year, downloads, last-month downloads, license, pages, PDF link, EPUB link, item URL).
2. Looks up one item directly by URL (NASA's `Apollo11Audio`) and prints how many MP3s and hours of audio it holds.

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>
python example.py "moby dick"
```

## Node.js

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/internet-archive-scraper').call({
    queries: ['creator:"Mark Twain"'],
    mediaTypes: ['texts', 'audio'],
    sortBy: 'downloads',
    maxResults: 50,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
items.forEach((i) => console.log(i.downloads, i.mediaType, i.title));
```

## Input

| Field | Default | What it does |
|---|---|---|
| `queries` | - | Searches, one per entry. Plain words must all match; advanced syntax works: `title:(moby dick)`, `creator:"Mark Twain"`, `subject:jazz` |
| `searchIn` | `metadata` | `metadata` (title, subjects, creator; precise), `title`, or `everything` (full text; broad, noisy) |
| `mediaTypes` | all | `texts`, `movies`, `audio`, `software`, `image`, `data`, `web`, `collection`, `etree` |
| `sortBy` | `relevance` | `downloads`, `downloadsThisWeek`, `newestUploads`, `oldestUploads`, `dateNewest`, `dateOldest`, `titleAZ`, `rating` |
| `maxResults` | 100 | Items per query, up to 10,000 |
| `collection` | - | Collection ID(s), e.g. `gutenberg`, `prelinger`, `nasa` |
| `yearFrom` / `yearTo` | - | Publication year range |
| `language` | - | e.g. `eng`, `fre`, `English` |
| `includeFiles` | false | Adds the file list with direct download links |
| `fileFormats` | all | With files on, keep only these formats/extensions, e.g. `pdf`, `epub`, `mp3`, `h.264` |
| `identifiers` | - | Item IDs or `archive.org/details/...` URLs to look up directly (always includes files) |

## Output sample

Real items from a 25 Sep 2026 run (`apollo 11` and `moby dick`, sorted by downloads; lists trimmed):

```json
[
  {
    "query": "apollo 11",
    "identifier": "Apollo11Audio",
    "title": "Apollo 11",
    "mediaType": "audio",
    "creator": "NASA",
    "subjects": ["NASA", "Apollo 11", "Apollo 11 MOCR ACR Collection"],
    "collections": ["nasaaudiocollection", "nasa", "apolloaudiocollection"],
    "licenseUrl": "http://creativecommons.org/publicdomain/mark/1.0/",
    "downloads": 295152,
    "downloadsLastWeek": 726,
    "downloadsLastMonth": 2442,
    "favorites": 256,
    "reviewCount": 10,
    "avgRating": 5,
    "url": "https://archive.org/details/Apollo11Audio",
    "filesCount": 110,
    "files": [
      {
        "name": "11-03301.mp3",
        "format": "VBR MP3",
        "source": "original",
        "sizeBytes": 71183839,
        "lengthSeconds": 4448.83,
        "md5": "b97628e961d17ced7c603cc9cad459b6",
        "url": "https://archive.org/download/Apollo11Audio/11-03301.mp3"
      }
    ]
  },
  {
    "query": "moby dick",
    "identifier": "mobydickorwhale01melvuoft",
    "title": "Moby-Dick; or, The whale",
    "mediaType": "texts",
    "creator": "Melville, Herman, 1819-1891",
    "year": 1922,
    "publisher": "London Constable",
    "language": ["eng"],
    "collections": ["robarts", "toronto", "university_of_toronto"],
    "downloads": 135030,
    "downloadsLastMonth": 3738,
    "pageCount": 398,
    "url": "https://archive.org/details/mobydickorwhale01melvuoft",
    "files": [
      {
        "name": "mobydickorwhale01melvuoft.epub",
        "format": "EPUB",
        "sizeBytes": 1433807,
        "url": "https://archive.org/download/mobydickorwhale01melvuoft/mobydickorwhale01melvuoft.epub"
      }
    ]
  }
]
```

Fill rates from a 300-item test run: identifier, title, media type, collections, downloads and links 100%; description 99%; subjects 97%; creator 89%; date/year 78%; language 68%; license URL 44% (only where the uploader set one).

## Price

**$1.00 per 1,000 results** (one result = one archive.org item, with or without its file list). 100 items = $0.10, 10,000 items = $10. Failed requests, missing items and duplicates aren't charged. Apify's free plan includes $5 of monthly credit.

## Limits

- 10,000 results per query (archive.org's search API won't page deeper). Split big searches by year, media type or collection.
- File lists cost one extra request per item; items with hundreds of files take 1-2 seconds each.
- Metadata is whatever uploaders entered: missing dates, creators or licenses come back as `null`.
- `searchIn: "everything"` is noisy; the default metadata search is more precise.
- The actor returns download URLs; it doesn't download the files. Respect each item's license.
- Wayback Machine (archived websites) is not covered.

## Links

- Actor on Apify Store: https://apify.com/rel8ble/internet-archive-scraper
- Apify Python client: https://docs.apify.com/api/client/python

## License

MIT for the code in this repo.
