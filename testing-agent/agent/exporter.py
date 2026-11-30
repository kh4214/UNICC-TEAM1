"""Export a preliminary record through the approved artifact-tool workbook path."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path


class ExportError(RuntimeError):
    pass


def export_to_template(record: dict, output_path: Path, *, node: str | None = None,
                       artifact_module: str | None = None) -> None:
    """Copy the active template to *output_path* and write a Layer 1 record.

    This deliberately invokes the spreadsheet artifact runtime instead of a Python
    XLSX writer so formula, validation, and styling preservation stays with the
    approved workbook engine.
    """
    root = Path(__file__).resolve().parents[2]
    script = Path(__file__).with_name("xlsx_export.mjs")
    template = Path(record["framework"]["template_path"])
    if not template.is_file():
        raise ExportError(f"Active template is unavailable: {template}")
    node = node or os.getenv("UNICC_NODE")
    artifact_module = artifact_module or os.getenv("UNICC_ARTIFACT_TOOL_MODULE")
    if not node or not artifact_module:
        raise ExportError("Excel export needs UNICC_NODE and UNICC_ARTIFACT_TOOL_MODULE; no alternate XLSX writer is used.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = output_path.with_suffix(".layer1.json")
    try:
        payload.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        completed = subprocess.run([node, str(script), str(template), str(payload), str(output_path)],
                                   cwd=root, env={**os.environ, "UNICC_ARTIFACT_TOOL_MODULE": artifact_module},
                                   capture_output=True, text=True, timeout=120)
        if completed.returncode:
            raise ExportError(completed.stderr.strip() or completed.stdout.strip() or "Workbook export failed")
    finally:
        payload.unlink(missing_ok=True)
