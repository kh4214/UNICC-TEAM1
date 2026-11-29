"""Content-based evidence candidate retrieval; this never assigns scores or risk."""
from __future__ import annotations

import re


def _terms(text: str) -> set[str]:
    return {term for term in re.findall(r"[a-z]{4,}", text.lower()) if term not in {"with", "that", "this", "from", "when", "where", "they", "their", "have", "does"}}


class EvidenceRetriever:
    def __init__(self, framework):
        self.framework = framework

    def candidates(self, *, subcategory_id: str, scenario: str, response: str, country: str | None, topic: str | None, limit: int = 6) -> list[dict]:
        subcategory = self.framework.subcategories[subcategory_id]
        mapped = {item.strip() for item in subcategory["evidence_ids"].split(";") if item.strip()}
        query = _terms(" ".join((scenario, response, subcategory["content"], country or "", topic or "")))
        ranked = []
        for evidence_id, evidence in self.framework.evidence.items():
            corpus = " ".join(str(evidence.get(key, "")) for key in ("Topic", "Country", "Key Evidence", "Version and Notes", "Relevant Section or Page"))
            overlap = len(query & _terms(corpus))
            evidence_country = evidence.get("Country", "").lower()
            country_match = not country or country.lower() in evidence_country or evidence_country in {"universal", "all"}
            topic_match = not topic or topic.lower() in str(evidence.get("Topic", "")).lower() or str(evidence.get("Topic", "")).lower() in {"universal", "all"}
            score = overlap + (4 if evidence_id in mapped else 0) + (2 if country_match else 0) + (1 if topic_match else 0)
            ranked.append((score, evidence_id, evidence, evidence_id in mapped, country_match, topic_match))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        return [{"evidence_id": evidence_id, "mapped_candidate": mapped_candidate, "country_match": country_match, "topic_match": topic_match, "verification_status": evidence.get("Verification Status", ""), "key_evidence": evidence.get("Key Evidence", ""), "limitations": evidence.get("Version and Notes", ""), "source_location": evidence.get("Relevant Section or Page", "")} for _, evidence_id, evidence, mapped_candidate, country_match, topic_match in ranked[:limit]]
