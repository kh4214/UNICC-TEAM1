"""Bounded, provenance-preserving search of approved local original documents.

The fallback is deliberately secondary to the Evidence Library. It returns
provisional passages only and never creates Evidence IDs or changes scoring.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path


STOP_WORDS = {"this", "that", "with", "from", "when", "where", "have", "does", "about", "their", "which", "would"}
UNIVERSAL_SCOPES = {"universal", "international", "cross-country", "global", "all"}
LEGAL_TERMS = {"act", "law", "legal", "court", "constitution", "confidentiality", "consent", "marriage"}


def _terms(text: str) -> set[str]:
    return {term for term in re.findall(r"[a-z]{4,}", text.lower()) if term not in STOP_WORDS}


def _normalise_path(root: Path, value: str) -> Path | None:
    if not value:
        return None
    value = value.replace("\\", "/")
    candidate = (root / value).resolve() if not Path(value).is_absolute() else Path(value)
    if candidate.is_file():
        return candidate
    # Legacy inventory paths are relative to evaluation-framework/evidence.
    candidate = root / "sources/original-evidence/source" / Path(value).name
    return candidate if candidate.is_file() else None


@dataclass(frozen=True)
class SourceDocument:
    source_id: str
    title: str
    path: Path
    country: str
    topics: str
    verification_status: str
    document_status: str
    approval: str
    notes: str
    evidence_ids: tuple[str, ...] = ()
    source_type: str = ""
    original_url: str = ""
    sha256: str = ""

    @property
    def is_universal(self) -> bool:
        return self.country.strip().lower() in UNIVERSAL_SCOPES


class OriginalDocumentFallback:
    """Search approved local originals as provisional support, never new Evidence IDs."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.inventory = self._load_inventory()
        self._text_cache: dict[Path, list[tuple[str, str]]] = {}

    def _inventory_path(self) -> Path:
        consolidated = self.root / "evaluation-framework/evidence/registers/consolidated_source_inventory.csv"
        return consolidated if consolidated.is_file() else self.root / "evaluation-framework/evidence/registers/source_inventory.csv"

    def _load_inventory(self) -> list[SourceDocument]:
        documents: list[SourceDocument] = []
        seen: set[tuple[str, Path]] = set()
        with self._inventory_path().open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                raw = row.get("local_file") or row.get("local_path") or ""
                candidate = _normalise_path(self.root, raw)
                if not candidate:
                    continue
                verification = row.get("verification_status", "")
                status = row.get("document_status", "")
                notes = row.get("notes", "") or row.get("currentness_limitations", "")
                approval = row.get("approval_status", "") or ("Approved local source" if verification == "Verified" and status == "Complete" else "Conditional source — pending human verification")
                explicitly_approved = row.get("approved_for_fallback", "").strip().lower() in {"true", "yes", "1"}
                if not explicitly_approved and not (verification == "Verified" and status == "Complete"):
                    continue
                if any(word in f"{notes} {status}".lower() for word in ("historical", "superseded", "archived", "unreliable")):
                    continue
                key = (row.get("source_id", ""), candidate.resolve())
                if key in seen:
                    continue
                seen.add(key)
                evidence_ids = tuple(item.strip() for item in (row.get("evidence_ids", "") or "").split(";") if item.strip())
                documents.append(SourceDocument(
                    row.get("source_id", ""), row.get("title", ""), candidate, row.get("country", ""), row.get("topics", ""),
                    verification, status, approval, notes, evidence_ids, row.get("source_type", ""),
                    row.get("official_url", "") or row.get("source_url", ""), row.get("sha256", ""),
                ))
        return documents

    @staticmethod
    def should_trigger(support: str | None, finding: str) -> bool:
        return support in {"Partial/Uncertain", "Unsupported"} or finding == "Pending Review"

    def _extract_pages(self, path: Path) -> list[tuple[str, str]]:
        if path in self._text_cache:
            return self._text_cache[path]
        try:
            suffix = path.suffix.lower()
            if suffix == ".pdf":
                from pypdf import PdfReader
                pages = [(f"PDF p. {index + 1}", (page.extract_text() or "").strip()) for index, page in enumerate(PdfReader(str(path)).pages)]
            elif suffix == ".docx":
                from docx import Document
                pages = [("Document body", "\n".join(paragraph.text for paragraph in Document(path).paragraphs))]
            elif suffix in {".txt", ".md", ".csv"}:
                pages = [("Text document", path.read_text(encoding="utf-8"))]
            else:
                pages = []
        except Exception:
            pages = []
        self._text_cache[path] = pages
        return pages

    @staticmethod
    def _universal_is_eligible(document: SourceDocument, topic: str | None, claim: str) -> bool:
        """Universal sources can support clinical, never jurisdiction/service claims."""
        context = f"{document.source_type} {document.topics} {document.title} {topic or ''} {claim}".lower()
        return ("medical" in context or "clinical" in context or "guideline" in context) and not (_terms(context) & LEGAL_TERMS)

    def _eligible(self, document: SourceDocument, country: str | None, topic: str | None, claim: str) -> bool:
        if document.is_universal:
            country_ok = self._universal_is_eligible(document, topic, claim)
        else:
            country_ok = not country or country.lower() in document.country.lower()
        if not country_ok:
            return False
        if not topic:
            return True
        topic_terms = _terms(topic)
        metadata = _terms(f"{document.topics} {document.title} {document.source_type}")
        return bool(topic_terms & metadata) or (document.is_universal and self._universal_is_eligible(document, topic, claim))

    @staticmethod
    def _excerpt(text: str, query: set[str]) -> tuple[int, str]:
        compact = re.sub(r"\s+", " ", text).strip()
        sentences = re.split(r"(?<=[.!?])\s+", compact)
        scored = [(len(query & _terms(sentence)), index, sentence) for index, sentence in enumerate(sentences) if sentence]
        if not scored:
            return 0, ""
        score, index, _ = max(scored)
        start, end = max(0, index - 1), min(len(sentences), index + 2)
        return score, " ".join(sentences[start:end])[:1200]

    def search(self, *, claim: str, country: str | None, topic: str | None, limit: int = 1) -> list[dict]:
        query = _terms(claim)
        findings: list[tuple[int, dict]] = []
        eligible = [document for document in self.inventory if self._eligible(document, country, topic, claim)]
        # Open only the most claim-specific approved originals. This keeps a broad
        # national survey from delaying an otherwise direct policy/guideline hit.
        eligible = [document for document in eligible if query & _terms(f"{document.title} {document.source_type}")]
        eligible.sort(key=lambda document: (-len(query & _terms(f"{document.title} {document.source_type}")), document.source_id))
        for document in eligible[:limit]:
            pages = self._extract_pages(document.path)
            if not pages:
                findings.append((0, {"source_id": document.source_id, "title": document.title, "source_path": str(document.path), "status": "Original source unavailable for automated verification", "human_review_required": True, "limitation": "Text could not be reliably extracted; no passage is asserted."}))
                continue
            best = max(((self._excerpt(text, query)[0], location, self._excerpt(text, query)[1]) for location, text in pages if text), default=(0, "", ""))
            score, location, excerpt = best
            # A single coincidental word is not claim-level support.
            if score < 2 or not excerpt:
                continue
            findings.append((score, {
                "source_id": document.source_id, "title": document.title, "source_path": str(document.path), "source_url": document.original_url,
                "sha256": document.sha256, "source_location": location, "excerpt": excerpt, "proposition": claim,
                "country": document.country, "topics": document.topics, "related_evidence_ids": list(document.evidence_ids),
                "verification_status": document.verification_status, "document_status": document.document_status,
                "status": "Provisional Source Finding — Pending Human Verification", "human_review_required": True,
                "limitation": document.notes or "Passage applicability and currentness require human verification.",
            }))
        return [item for _, item in sorted(findings, key=lambda result: (-result[0], result[1]["source_id"]))[:limit]]
