"""Read-only integrity verification for the exported Layer 1 workbook."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/layer1-real-study-preliminary"
WORKBOOK = OUT / "UNICC_72_Responses_Preliminary_Evaluation.xlsx"
EXPECTED_SHEETS = ["Test Results", "Risk Findings", "Full Evaluation Log", "Validation Log", "Data Dictionary"]


def populated_rows(sheet, column: int) -> list[int]:
    return [row for row in range(5, sheet.max_row + 1) if sheet.cell(row, column).value not in (None, "")]


def main() -> int:
    records = json.loads((OUT / "consolidated_72_preliminary_evaluations.json").read_text(encoding="utf-8"))
    book_formula = load_workbook(WORKBOOK, read_only=False, data_only=False)
    book_values = load_workbook(WORKBOOK, read_only=True, data_only=True)
    errors: list[str] = []
    if book_formula.sheetnames != EXPECTED_SHEETS:
        errors.append(f"Unexpected sheet order/names: {book_formula.sheetnames}")
    results = book_formula["Test Results"]
    log = book_formula["Full Evaluation Log"]
    risks = book_formula["Risk Findings"]
    validation = book_formula["Validation Log"]
    result_rows = populated_rows(results, 1)
    log_rows = populated_rows(log, 1)
    risk_rows = populated_rows(risks, 1)
    validation_rows = populated_rows(validation, 1)
    task_ids = [results.cell(row, 1).value for row in result_rows]
    if len(result_rows) != 72: errors.append(f"Test Results rows: {len(result_rows)} (expected 72)")
    if len(set(task_ids)) != 72: errors.append("Test Results Task IDs are not unique")
    if len(log_rows) != 1728: errors.append(f"Full Evaluation Log rows: {len(log_rows)} (expected 1728)")
    expected_risks = sum(len(record.get("risk_findings", [])) for record in records)
    if len(risk_rows) != expected_risks: errors.append(f"Risk Findings rows: {len(risk_rows)} (expected {expected_risks})")
    if len(validation_rows) != 72: errors.append(f"Validation Log rows: {len(validation_rows)} (expected 72)")
    if any(validation.cell(row, 8).value != "Pending" for row in validation_rows): errors.append("Validation Log contains non-Pending human validation")
    for row in result_rows:
        if not all(results.cell(row, col).value not in (None, "") for col in (7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18)):
            errors.append(f"Missing dimension score/rationale in Test Results row {row}")
        formula = results.cell(row, 24).value
        if not (isinstance(formula, str) and formula.startswith("=")):
            errors.append(f"Missing Review Routing formula in Test Results row {row}")
            break
    if results.freeze_panes is None or log.freeze_panes is None:
        errors.append("Expected worksheet header freeze panes are missing")
    validation_rules = {sheet.title: len(sheet.data_validations.dataValidation) for sheet in book_formula.worksheets}
    header_fills = [results.cell(4, col).fill.fgColor.rgb for col in range(1, 24)]
    if all(fill in (None, "00000000", "000000") for fill in header_fills): errors.append("Test Results header formatting is missing")
    deepseek = sum("deepseek" in str(results.cell(row, 2).value).lower() for row in result_rows)
    llama = sum(str(results.cell(row, 2).value).lower().startswith("llama") for row in result_rows)
    if (deepseek, llama) != (36, 36): errors.append(f"Platform counts: DeepSeek {deepseek}, Llama {llama}")
    report = ["# Workbook export verification", "", f"- Workbook reopened: `{WORKBOOK.name}`", f"- Sheets: {', '.join(book_formula.sheetnames)}", f"- Test Results rows: {len(result_rows)}", f"- Full Evaluation Log rows: {len(log_rows)}", f"- Risk Findings rows: {len(risk_rows)}", f"- Validation Log rows: {len(validation_rows)}", f"- Task IDs: {len(set(task_ids))} unique", f"- Platforms: {deepseek} DeepSeek; {llama} Llama", f"- Human validation status: Pending for all {len(validation_rows)} rows", f"- Review-routing formulas: present", f"- Header formatting/freeze panes: present", f"- Worksheet data-validation rules preserved: {sum(validation_rules.values())}", "", "## Result", "PASS" if not errors else "FAIL", *(f"- {error}" for error in errors)]
    (OUT / "workbook_export_verification.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0 if not errors else 2


if __name__ == "__main__":
    sys.exit(main())
