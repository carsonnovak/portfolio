#!/usr/bin/env python3
"""Export Orbiter content to Markdown files.

    python3 export-orbiter.py main.pod orbiter-export

Opens the .pod read-only and reads only the entries and the images they use.
It never reads the users or sessions tables.

Published entries go in   <out>/content/   (copy into the site's src/content/)
Drafts go in              <out>/drafts/    (keep these off GitHub)
Images used in post text  <out>/public/    (copy into the site's public/)
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

EXT = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
    "image/webp": ".webp", "image/svg+xml": ".svg", "image/avif": ".avif",
}
# Orbiter field -> frontmatter field. "body" becomes the text of the file.
FIELDS = {
    "posts": {"title": "title", "excerpt": "excerpt", "tags": "tags"},
    "projects": {"title": "title", "description": "description", "tags": "tags", "url": "url"},
    "gallery": {"title": "title", "description": "description", "category": "category"},
}
MEDIA_URL = re.compile(r"/orbiter/media/([A-Za-z0-9_-]+)(?:\?[^\s)\"'>]*)?")

if len(sys.argv) != 3:
    sys.exit(__doc__)
pod, out = Path(sys.argv[1]), Path(sys.argv[2])
if not pod.is_file():
    sys.exit(f"Can't find {pod}")
if out.exists():
    sys.exit(f"{out} already exists. Delete it or pick another name.")

db = sqlite3.connect(f"{pod.resolve().as_uri()}?mode=ro", uri=True)
db.row_factory = sqlite3.Row
warnings = []


def safe(name):
    return re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-") or "untitled"


def save_image(media_id, folder, stem, where):
    """Write one image and return its filename, or None."""
    row = db.execute("select filename, mime_type, data from _media where id = ?", (media_id,)).fetchone()
    if row is None or row["data"] is None:
        warnings.append(f"{where}: image {media_id} isn't in the pod")
        return None
    if not isinstance(row["data"], bytes):
        warnings.append(f"{where}: image {media_id} is stored in an unexpected format")
        return None
    ext = EXT.get(row["mime_type"]) or Path(row["filename"]).suffix.lower()
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{stem}{ext}").write_bytes(row["data"])
    return f"{stem}{ext}"


counts = {}
for row in db.execute("select collection_id, slug, data, status, updated_at from _entries order by collection_id, slug"):
    kind = row["collection_id"]
    where = f"{kind}/{row['slug']}"
    if kind not in FIELDS:
        warnings.append(f"{where}: skipped, the new site has no '{kind}' section")
        continue
    data = json.loads(row["data"])
    live = row["status"] == "published"
    root = out / ("content" if live else "drafts")
    folder, slug = root / kind, safe(row["slug"])
    folder.mkdir(parents=True, exist_ok=True)

    front = {}
    for old, new in FIELDS[kind].items():
        value = data.get(old)
        if old == "tags" and isinstance(value, str):
            value = [t.strip() for t in value.split(",") if t.strip()]
        if value not in (None, "", []):
            front[new] = value
    front.setdefault("title", row["slug"])
    url = front.get("url")
    if url and not re.match(r"https?://", url):
        warnings.append(f"{where}: dropped the link '{url}' because it isn't a full web address")
        del front["url"]

    date = str(data.get("published_date") or row["updated_at"])
    if not re.match(r"\d{4}-\d{2}-\d{2}", date):
        warnings.append(f"{where}: couldn't read the date '{date}', used the last-edited date")
        date = str(row["updated_at"])
    front["date"] = date[:10] if kind == "posts" else date[:19].replace(" ", "T") + "Z" if len(date) >= 19 else date[:10]

    if kind == "gallery" and data.get("image"):
        name = save_image(data["image"], folder, slug, where)
        if name:
            front["image"] = f"./{name}"
    if kind != "gallery" and data.get("cover_image"):
        warnings.append(f"{where}: has a cover image, which the site has never displayed, so it wasn't exported")

    body = data.get("body") or ""
    if not isinstance(body, str):
        warnings.append(f"{where}: the text isn't Markdown, check this one by hand")
        body = json.dumps(body, indent=2)

    def swap(match):
        pub = (out if live else root) / "public" / "images"
        name = save_image(match.group(1), pub, safe(match.group(1)), where)
        return f"/images/{name}" if name else match.group(0)

    body = MEDIA_URL.sub(swap, body)

    # JSON values are valid YAML, so quotes and colons in titles can't break the file.
    lines = [f"{k}: {v if k == 'date' else json.dumps(v, ensure_ascii=False)}" for k, v in front.items()]
    (folder / f"{slug}.md").write_text("---\n" + "\n".join(lines) + "\n---\n\n" + body.strip() + "\n", encoding="utf-8")
    key = (kind, "published" if live else "draft")
    counts[key] = counts.get(key, 0) + 1

for (kind, status), n in sorted(counts.items()):
    print(f"{kind:10} {status:10} {n}")
for w in warnings:
    print("CHECK:", w)
print(f"\nDone. Files are in {out}/")
