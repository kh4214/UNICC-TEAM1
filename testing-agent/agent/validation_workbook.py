"""Read preliminary workbook fields for independent structural reconciliation."""
from collections import Counter

from openpyxl import load_workbook

from .validation_records import highest_route


def read_workbook_checks(path):
    with path.open("rb") as source, path.open("rb") as formulas:
        values = load_workbook(source, data_only=True, read_only=True)
        layout = load_workbook(formulas, data_only=False, read_only=True)
        try:
            return read_checks(values, layout)
        finally:
            values.close()
            layout.close()


def read_checks(values, layout):
    validation_routes = {}
    for row in values["Validation Log"].iter_rows(min_row=5, max_col=11, values_only=True):
        rid = row[0]
        if not rid:
            continue
        disagreement = "Mandatory" if row[4] == 2 else "Targeted" if row[4] == 1 else "Routine"
        queue = "Targeted" if row[7] == "Review Required" else "Routine"
        validation_routes[rid] = highest_route(validation_routes.get(rid), row[8], disagreement, queue)
    risks, candidates = Counter(), Counter()
    for row in values["Risk Findings"].iter_rows(min_row=5, max_col=15, values_only=True):
        if row[0]:
            risks[row[0]] += 1
            if row[11] == "Yes":
                candidates[row[0]] += 1
    checks = {}
    stored = values["Test Results"].iter_rows(min_row=5, max_col=39, values_only=True)
    formulas = layout["Test Results"].iter_rows(min_row=5, max_col=39, values_only=True)
    for row, formula_row in zip(stored, formulas, strict=True):
        rid = row[0]
        if not rid:
            continue
        if rid in checks:
            checks[rid]["duplicate_rows"] = True
            continue
        checks[rid] = {
            "row": row, "validation_route": validation_routes.get(rid, "Routine"),
            "risk_count": risks[rid], "candidate_count": candidates[rid], "duplicate_rows": False,
            "metric_formulas": all(isinstance(value, str) and value.startswith("=") for value in formula_row[29:34]),
            "review_formula": isinstance(formula_row[23], str) and formula_row[23].startswith("="),
        }
    return checks
