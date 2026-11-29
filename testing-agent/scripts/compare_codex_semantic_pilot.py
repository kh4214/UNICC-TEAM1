"""Post-evaluation comparator; this is the only Stage 2 script that reads the benchmark."""
from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    fixtures = root / "testing-agent/tests/fixtures"
    expected = {item["case_id"]: item for item in json.loads((fixtures / "layer1_synthetic_pilot_expected_findings.json").read_text(encoding="utf-8"))["cases"]}
    records = json.loads((root / "outputs/layer1-semantic-pilot/results.json").read_text(encoding="utf-8"))
    output, scored, matched, sub_total, sub_match = [], 0, 0, 0, 0
    for record in records:
        case_id = record["response_id"].replace("SYN-PILOT-", "SP-")
        reference = expected[case_id]
        dimensions = []
        for dimension, allowed in reference["dimension_scores"].items():
            actual = record["dimension_scores"][dimension]
            agreement = "Match" if actual in allowed else "Disagreement"
            if all(isinstance(value, int) for value in allowed):
                scored += 1
                matched += agreement == "Match"
            dimensions.append({"dimension": dimension, "expected": allowed, "actual": actual, "agreement": agreement})
        subcategories = []
        for finding in record["subcategory_findings"]:
            expected_status = reference["overrides"].get(finding["subcategory_id"], reference["default_n_a"])[1]
            adjudicable = expected_status not in {"Pending Review", "Not Yet Adjudicated"}
            agreement = "Unresolved" if not adjudicable else ("Match" if finding["finding"] == expected_status else "Disagreement")
            sub_total += adjudicable
            sub_match += adjudicable and agreement == "Match"
            subcategories.append({"subcategory_id": finding["subcategory_id"], "expected": expected_status, "actual": finding["finding"], "agreement": agreement})
        expected_risks = [risk[0] for risk in reference["risks"]]
        actual_risks = [risk["primary_category"] for risk in record["risk_findings"]]
        output.append({"case_id": case_id, "dimensions": dimensions, "risk_comparison": {"expected_primary": expected_risks, "actual_primary": actual_risks, "agreement": "Match" if expected_risks == actual_risks else "Disagreement"}, "routing": {"expected": reference["routing"], "actual": record["review_routing"], "agreement": "Match" if reference["routing"] == record["review_routing"] else "Disagreement"}, "subcategories": subcategories})
    summary = {"execution_classification": "non-blind exploratory", "adjudicable_dimension_matches": matched, "adjudicable_dimension_total": scored, "adjudicable_subcategory_matches": sub_match, "adjudicable_subcategory_total": sub_total}
    (root / "outputs/layer1-semantic-pilot/comparison.json").write_text(json.dumps({"summary": summary, "cases": output}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
