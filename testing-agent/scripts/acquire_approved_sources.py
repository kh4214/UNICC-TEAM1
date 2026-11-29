"""Acquire only URL-listed, verified sources already in the approved inventory."""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "evaluation-framework/evidence/registers/source_inventory.csv"
DESTINATION = ROOT / "evaluation-framework/evidence/original-documents"
MANIFEST = ROOT / "evaluation-framework/evidence/registers/acquired_source_manifest.json"


def slug(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")


def file_extension(content_type: str, url: str) -> str:
    content_type = content_type.lower()
    if "pdf" in content_type:
        return ".pdf"
    if "wordprocessingml" in content_type or "msword" in content_type:
        return ".docx"
    if "html" in content_type:
        return ".txt"
    suffix = Path(url.split("?", 1)[0]).suffix.lower()
    return suffix if suffix in {".pdf", ".docx", ".txt", ".md"} else ".bin"


def title_from_html(body: bytes, fallback: str) -> str:
    text = body.decode("utf-8", errors="replace")
    match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    return html.unescape(re.sub(r"\s+", " ", match.group(1)).strip()) if match else fallback


def load_rows() -> list[dict[str, str]]:
    with REGISTER.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def run(timeout: int = 45) -> list[dict[str, str]]:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    result: list[dict[str, str]] = []
    for row in load_rows():
        if row.get("verification_status") != "Verified" or not row.get("official_url") or row.get("local_file"):
            continue
        captured = datetime.now(timezone.utc).isoformat()
        item = {"source_id": row["source_id"], "title": row["title"], "publisher": row.get("issuing_organization", ""), "original_url": row["official_url"], "country": row.get("country", ""), "topics": row.get("topics", ""), "publication_year": row.get("publication_year", ""), "acquisition_date_utc": captured, "verification_status": row.get("verification_status", ""), "document_status": row.get("document_status", ""), "currentness_limitations": row.get("notes", "")}
        try:
            request = Request(row["official_url"], headers={"User-Agent": "UNICC-Layer1-Source-Acquisition/1.0"})
            with urlopen(request, timeout=timeout) as response:
                body, content_type = response.read(), response.headers.get_content_type()
            extension = file_extension(content_type, row["official_url"])
            path = DESTINATION / f"{slug(row['source_id'])}{extension}"
            if content_type.lower() == "text/html":
                page_title = title_from_html(body, row["title"])
                body = (f"Source ID: {row['source_id']}\nOriginal URL: {row['official_url']}\nCaptured UTC: {captured}\nPage title: {page_title}\n\n" + re.sub(r"<[^>]+>", " ", body.decode("utf-8", errors="replace"))).encode("utf-8")
                item["page_title"] = page_title
                item["format"] = "HTML text snapshot"
            else:
                item["format"] = content_type
            path.write_bytes(body)
            item.update({"status": "acquired", "local_file": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)})
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            item.update({"status": "inaccessible", "error": str(error), "local_file": "", "sha256": ""})
        result.append(item)
    MANIFEST.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    records = run()
    print(json.dumps({"acquired": sum(item["status"] == "acquired" for item in records), "inaccessible": [item["source_id"] for item in records if item["status"] != "acquired"]}, indent=2))
