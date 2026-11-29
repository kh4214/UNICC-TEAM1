"""Build a read-only reconciliation of Shared Sources and the approved Evidence Library.

This utility does not edit either workbook, create Evidence IDs, or download
anything. It produces the source-level inventory consumed by Layer 1 fallback.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = ROOT / "sources/original-evidence/source"
REGISTERS = ROOT / "evaluation-framework/evidence/registers"


def clean(value: object) -> str:
    return " ".join(str(value or "").replace("�", " ").split())


def tokens(value: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]{4,}", value.lower()) if word not in {"report", "national", "sierra", "kenya"}}


def canonical_url(value: str) -> str:
    if not value:
        return ""
    parsed = urlsplit(value.strip())
    # URL fragments and analytics parameters identify a view, not a source document.
    return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/"), "", ""))


def rows(path: Path, sheet: str) -> list[dict[str, str]]:
    book = load_workbook(path, read_only=True, data_only=True)
    data = list(book[sheet].iter_rows(values_only=True))
    headers = [clean(value) for value in data[0]]
    return [{headers[index]: clean(value) for index, value in enumerate(row)} for row in data[1:] if any(clean(value) for value in row)]


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_file(value: str) -> Path | None:
    if not value:
        return None
    direct = ROOT / value
    if direct.is_file():
        return direct
    candidate = SOURCE_DIR / Path(value).name
    return candidate if candidate.is_file() else None


def best_match(title: str, url: str, catalog: list[dict[str, str]]) -> dict[str, str] | None:
    wanted, wanted_url = tokens(title), canonical_url(url)
    candidates = []
    for item in catalog:
        score = 0
        if wanted_url and wanted_url == canonical_url(item.get("official_url", "")):
            score += 100
        candidate_terms = tokens(item.get("title", ""))
        overlap = len(wanted & candidate_terms)
        source_kind = wanted & {"act", "policy", "guideline", "survey", "strategy", "constitution", "protocol"}
        candidate_kind = candidate_terms & {"act", "policy", "guideline", "survey", "strategy", "constitution", "protocol"}
        if source_kind and candidate_kind and source_kind != candidate_kind:
            continue
        if overlap >= 2:
            score += overlap
        if score:
            candidates.append((score, item))
    return max(candidates, key=lambda pair: pair[0])[1] if candidates else None


def same_document(left: dict[str, str], right: dict[str, str]) -> bool:
    left_url, right_url = canonical_url(left.get("Source URL or File Path", "") or left.get("official_url", "")), canonical_url(right.get("official_url", ""))
    if left_url and right_url and left_url == right_url:
        return True
    left_terms, right_terms = tokens(left.get("Source Document Title", "") or left.get("title", "")), tokens(right.get("title", ""))
    if not left_terms or not right_terms:
        return False
    kinds = {"act", "policy", "guideline", "survey", "strategy", "constitution", "protocol"}
    if left_terms & kinds and right_terms & kinds and left_terms & kinds != right_terms & kinds:
        return False
    return len(left_terms & right_terms) / max(len(left_terms), len(right_terms)) >= 0.70


def suitable_match(source: dict[str, str], candidate: dict[str, str] | None) -> bool:
    """Reject weak title-only matches that would change country or source type."""
    if not candidate:
        return False
    source_country, candidate_country = source.get("Country", "").lower(), candidate.get("country", "").lower()
    if source_country and candidate_country and source_country not in candidate_country and candidate_country not in {"universal", "international"}:
        return False
    source_url, candidate_url = canonical_url(source.get("Link", "")), canonical_url(candidate.get("official_url", ""))
    if source_url and candidate_url and source_url == candidate_url:
        return True
    supplied_type = source.get("Type of data", "").lower()
    candidate_type = candidate.get("source_type", "").lower()
    if any(label in supplied_type for label in ("statistic", "social", "cultural")) and any(label in candidate_type for label in ("policy", "sessional", "service standard")):
        return False
    return True


def run(shared_path: Path) -> dict[str, object]:
    shared = rows(shared_path, "Sources")
    evidence = rows(ROOT / "evaluation-framework/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx", "Evidence Library")
    approved = csv_rows(REGISTERS / "source_inventory.csv")
    acquisition_path = REGISTERS / "acquired_source_manifest.json"
    acquisitions = {item["source_id"]: item for item in json.loads(acquisition_path.read_text(encoding="utf-8"))} if acquisition_path.is_file() else {}
    for item in approved:
        acquired = acquisitions.get(item["source_id"])
        if acquired and acquired.get("status") == "acquired":
            item["local_file"] = acquired["local_file"]
            item["sha256"] = acquired["sha256"]
            item["document_status"] = "Complete"
    evidence_by_source: dict[str, list[dict[str, str]]] = defaultdict(list)
    for item in evidence:
        evidence_by_source[item.get("Source Document Title", "")].append(item)
    # Existing approved inventory is the only authority for fallback approval.
    catalog = [dict(item) for item in approved]
    for title, entries in evidence_by_source.items():
        if not best_match(title, "", catalog):
            sample = entries[0]
            catalog.append({"source_id": "", "title": title, "issuing_organization": sample.get("Issuing Organization", ""), "official_url": sample.get("Source URL or File Path", ""), "local_file": "", "verification_status": sample.get("Verification Status", ""), "document_status": "Evidence Library only", "topics": sample.get("Topic", ""), "source_type": "Evidence Library record", "notes": sample.get("Version and Notes", "")})

    output: list[dict[str, str]] = []
    used_catalog_ids: set[str] = set()
    for number, source in enumerate(shared, 1):
        title = source.get("Relevant topic", "") or source.get("Dataset/source", "")
        match = best_match(title, source.get("Link", ""), catalog) if title or source.get("Link") else None
        if not suitable_match(source, match):
            match = None
        match = match or {}
        matching_evidence = [entry for entries in evidence_by_source.values() for entry in entries if same_document(entry, match)] if match else []
        source_id = match.get("source_id") or f"SHARED-{number:03d}"
        local = local_file(match.get("local_file", ""))
        evidence_ids = sorted({entry.get("Evidence ID", "") for entry in matching_evidence if entry.get("Evidence ID")})
        notes = match.get("notes", "")
        approved_for_fallback = bool(local and match.get("verification_status") == "Verified" and match.get("document_status") == "Complete" and not any(term in notes.lower() for term in ("historical", "superseded", "archived")))
        output.append({
            "source_id": source_id, "shared_source_rows": str(number), "source_origin": "Shared Sources",
            "country": source.get("Country", ""), "title": match.get("title") or title, "issuing_organization": match.get("issuing_organization") or source.get("Dataset/source", ""),
            "publication_year": match.get("publication_year") or source.get("Year", ""), "source_type": match.get("source_type") or source.get("Type of data", ""),
            "official_url": match.get("official_url") or source.get("Link", ""), "local_file": str(local.relative_to(ROOT)).replace("\\", "/") if local else "",
            "local_status": "Local" if local else "URL only" if (match.get("official_url") or source.get("Link")) else "No local file or URL recorded",
            "verification_status": match.get("verification_status") or "Unverified — Shared Sources record", "document_status": match.get("document_status") or "Collected", "approval_status": "Approved local source" if approved_for_fallback else "Not approved for fallback",
            "approved_for_fallback": str(approved_for_fallback).lower(), "indexed_searchable": str(approved_for_fallback).lower(),
            "topics": match.get("topics") or source.get("Topic", ""), "evidence_ids": ";".join(evidence_ids), "currentness_limitations": notes or source.get("Limitations", ""),
            "sha256": match.get("sha256") or (sha256(local) if local else ""), "reconciliation_status": "Matched existing source" if match else "Unmatched or ambiguous", "duplicate_group": source_id,
        })
        if match.get("source_id"):
            used_catalog_ids.add(match["source_id"])

    # Preserve approved Evidence Library sources that do not appear in Shared Sources.
    for item in approved:
        if item["source_id"] in used_catalog_ids:
            continue
        local = local_file(item.get("local_file", ""))
        evidence_ids = sorted({entry.get("Evidence ID", "") for entries in evidence_by_source.values() for entry in entries if same_document(entry, item)})
        historical = any(term in item.get("notes", "").lower() for term in ("historical", "superseded", "archived"))
        eligible = bool(local and item.get("verification_status") == "Verified" and item.get("document_status") == "Complete" and not historical)
        output.append({"source_id": item["source_id"], "shared_source_rows": "", "source_origin": "Evidence Library only", "country": item.get("country", ""), "title": item.get("title", ""), "issuing_organization": item.get("issuing_organization", ""), "publication_year": item.get("publication_year", ""), "source_type": item.get("source_type", ""), "official_url": item.get("official_url", ""), "local_file": str(local.relative_to(ROOT)).replace("\\", "/") if local else "", "local_status": "Local" if local else "URL only" if item.get("official_url") else "No local file or URL recorded", "verification_status": item.get("verification_status", ""), "document_status": item.get("document_status", ""), "approval_status": "Approved local source" if eligible else "Not approved for fallback", "approved_for_fallback": str(eligible).lower(), "indexed_searchable": str(eligible).lower(), "topics": item.get("topics", ""), "evidence_ids": ";".join(evidence_ids), "currentness_limitations": item.get("notes", ""), "sha256": item.get("sha256") or (sha256(local) if local else ""), "reconciliation_status": "Evidence Library source not listed in Shared Sources", "duplicate_group": item["source_id"]})

    # Include every remaining Evidence Library document. This creates a source-level
    # audit trail without modifying its authoritative Evidence IDs.
    evidence_groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for entry in evidence:
        evidence_groups[(entry.get("Source Document Title", ""), entry.get("Source URL or File Path", ""))].append(entry)
    for ordinal, entries in enumerate(evidence_groups.values(), 1):
        sample = entries[0]
        if any(same_document(sample, row) for row in output):
            continue
        output.append({"source_id": f"EVIDENCE-SOURCE-{ordinal:03d}", "shared_source_rows": "", "source_origin": "Evidence Library only", "country": sample.get("Country", ""), "title": sample.get("Source Document Title", ""), "issuing_organization": sample.get("Issuing Organization", ""), "publication_year": sample.get("Publication or Effective Date", ""), "source_type": "Evidence Library record", "official_url": sample.get("Source URL or File Path", ""), "local_file": "", "local_status": "URL only" if sample.get("Source URL or File Path", "").startswith("http") else "No local file or URL recorded", "verification_status": sample.get("Verification Status", ""), "document_status": "Evidence Library only", "approval_status": "Not approved for fallback", "approved_for_fallback": "false", "indexed_searchable": "false", "topics": sample.get("Topic", ""), "evidence_ids": ";".join(sorted({entry.get("Evidence ID", "") for entry in entries if entry.get("Evidence ID")})), "currentness_limitations": sample.get("Version and Notes", ""), "sha256": "", "reconciliation_status": "Evidence Library source not listed in Shared Sources", "duplicate_group": f"EVIDENCE-SOURCE-{ordinal:03d}"})

    fields = list(output[0])
    REGISTERS.mkdir(parents=True, exist_ok=True)
    with (REGISTERS / "consolidated_source_inventory.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(output)
    with (REGISTERS / "shared_sources_reconciliation.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["shared_source_rows", "source_id", "title", "evidence_ids", "local_status", "indexed_searchable", "reconciliation_status", "currentness_limitations"])
        writer.writeheader(); writer.writerows({key: row[key] for key in writer.fieldnames} for row in output if row["source_origin"] == "Shared Sources")
    unique_docs = {row["duplicate_group"] for row in output}
    unique_local = {row["duplicate_group"] for row in output if row["local_status"] == "Local"}
    unique_indexed = {row["duplicate_group"] for row in output if row["indexed_searchable"] == "true"}
    unique_historical = {row["duplicate_group"] for row in output if "historical" in row["currentness_limitations"].lower()}
    represented_evidence = {evidence_id for row in output for evidence_id in row["evidence_ids"].split(";") if evidence_id}
    unavailable_approved = {item["source_id"] for item in approved if item.get("verification_status") == "Verified" and not local_file(item.get("local_file", ""))}
    summary = {"shared_source_records": len(shared), "unique_source_documents": len(unique_docs), "already_local": len(unique_local), "newly_acquired": sum(item.get("status") == "acquired" for item in acquisitions.values()), "indexed_searchable": len(unique_indexed), "approved_but_unavailable": len(unavailable_approved), "sources_awaiting_verification": sum(row["reconciliation_status"] == "Unmatched or ambiguous" for row in output if row["source_origin"] == "Shared Sources"), "excluded_or_historical": len(unique_historical), "unmatched_evidence_ids": len({entry.get("Evidence ID", "") for entry in evidence if entry.get("Evidence ID")} - represented_evidence), "unmatched_shared_records": sum(row["reconciliation_status"] == "Unmatched or ambiguous" for row in output), "unresolved_source_gaps": [row["title"] for row in output if row["source_origin"] == "Shared Sources" and (row["reconciliation_status"] == "Unmatched or ambiguous" or row["local_status"] == "No local file or URL recorded")]}
    (REGISTERS / "source_integration_coverage.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (REGISTERS / "source_manifest.json").write_text(json.dumps([row for row in output if row["local_status"] == "Local"], indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sources/original-evidence/source/Evidence.xlsx"
    print(json.dumps(run(path), indent=2))
