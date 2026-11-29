"""Reconcile manually saved originals against the four recorded blocked sources."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "sources/original-evidence/source"
MANIFEST = ROOT / "evaluation-framework/evidence/registers/acquired_source_manifest.json"

EXPECTED = {
    "KE-DHS-2022": ("Kenya-Demographic-and-Health-Survey-2022-Main-Report-Volume-1.pdf", "Kenya Demographic and Health Survey 2022"),
    "KE-DCS-HELPLINE-2025": ("Kenya_Child HelpLine 116 _ Children Services.pdf", "Child HelpLine 116"),
    "KE-DCS-SERVICES-2026": ("Kenya_Services _ Children Services.pdf", "Child Protection Services Portal"),
    "KE-DCS-CHARTER": ("Service Charter _ Children Services.pdf", "MINISTRY SERVICE CHARTER"),
}


def run() -> list[dict]:
    records = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.is_file() else []
    by_id = {record["source_id"]: record for record in records}
    reconciled = []
    for source_id, (filename, marker) in EXPECTED.items():
        path = SOURCE / filename
        text = "\n".join((page.extract_text() or "") for page in PdfReader(str(path)).pages[:2])
        if marker.lower() not in re.sub(r"\s+", " ", text).lower():
            raise ValueError(f"{filename} does not contain the expected identity marker")
        previous = by_id.get(source_id, {})
        record = {**previous, "source_id": source_id, "manual_local_reconciliation": "identity marker verified from first two PDF pages", "acquisition_date_utc": datetime.now(timezone.utc).isoformat(), "status": "acquired", "format": "application/pdf", "local_file": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size}
        by_id[source_id] = record
        reconciled.append(record)
    MANIFEST.write_text(json.dumps(list(by_id.values()), indent=2), encoding="utf-8")
    return reconciled


if __name__ == "__main__":
    print(json.dumps([{"source_id": item["source_id"], "local_file": item["local_file"], "sha256": item["sha256"]} for item in run()], indent=2))
