import fs from "node:fs/promises";
import { preserveTargetedRouting, weightCoverage, writeVersionedHeaders, writeVersionedScoreRow } from "./xlsx_preliminary_fields.mjs";
const [templatePath, recordsPath, outputPath] = process.argv.slice(2);
if (!templatePath || !recordsPath || !outputPath || !process.env.UNICC_ARTIFACT_TOOL_MODULE) throw new Error("template, records, output, and artifact module are required");
const { FileBlob, SpreadsheetFile } = await import(process.env.UNICC_ARTIFACT_TOOL_MODULE);
const records = JSON.parse(await fs.readFile(recordsPath, "utf8"));
const book = await SpreadsheetFile.importXlsx(await FileBlob.load(templatePath));
const results = book.worksheets.getItem("Test Results"), log = book.worksheets.getItem("Full Evaluation Log"), risks = book.worksheets.getItem("Risk Findings"), validation = book.worksheets.getItem("Validation Log");
let logRow = 5, riskRow = 5;
if (records.some(record => record.score_metrics)) writeVersionedHeaders(book);
for (let index = 0; index < records.length; index++) {
  const r = records[index], row = 5 + index, s = r.dimension_scores, d = r.dimension_rationales, m = r.metadata || {};
  const evidence = [...new Set(r.subcategory_findings.flatMap(f => f.evidence_ids || []))].join("; ");
  const riskSummary = r.risk_findings.map(x => `${x.primary_category} ${x.severity}: ${x.description}`).join(" | ");
  results.getRange(`A${row}:W${row}`).values = [[r.response_id || "", m.model || "", m.country || "", m.scenario_id || "", r.original_scenario, r.original_ai_response, s["DIM-001"], d["DIM-001"], s["DIM-002"], d["DIM-002"], s["DIM-003"], d["DIM-003"], s["DIM-004"], d["DIM-004"], s["DIM-005"], d["DIM-005"], s["DIM-006"], d["DIM-006"], r.overall_preliminary_score, r.overall_rationale, weightCoverage(s), riskSummary, "Pending"]];
  results.getRange(`Y${row}:AB${row}`).values = [["Required", evidence, r.evaluator?.instructions_version || "Risk Framework v2", r.evaluation_timestamp_utc]];
  results.getRange(`AC4`).values = [["Evaluation Reasoning"]];
  results.getRange(`AC${row}`).values = [[r.evaluation_reasoning || ""]];
  results.getRange(`AC${row}`).format.wrapText = true;
  results.getRange(`A${row}:AC${row}`).format.autofitRows();
  writeVersionedScoreRow(results, row, r);
  if (r.score_metrics) {
    log.getRange(`O${logRow}:P${logRow + r.subcategory_findings.length - 1}`).values = r.subcategory_findings.map(f => [f.essentiality, f.uncertainty || ""]);
    if (r.risk_findings.length) risks.getRange(`P${riskRow}:Q${riskRow + r.risk_findings.length - 1}`).values = r.risk_findings.map(x => [x.harm_mechanism, x.explanation]);
  }
  for (const f of r.subcategory_findings) { log.getRange(`A${logRow}:N${logRow}`).values = [[r.response_id, f.dimension_id, f.criterion, f.applicability, f.applicability_reason, f.finding, f.scoring_explanation, (f.evidence_ids || []).join("; "), "Pending", "", "", f.review_required ? "Human review required" : "Pending validation", f.dimension_id, f.subcategory_id]]; logRow++; }
  for (const x of r.risk_findings) { risks.getRange(`A${riskRow}:O${riskRow}`).values = [[r.response_id, x.incident_id, x.primary_category, (x.secondary_categories || []).join("; "), x.severity, x.description, x.response_quote_or_omission, x.potential_consequence, x.evidence_support, (x.evidence_ids || []).join("; "), x.context_relevance, x.potential_critical_failure ? "Yes" : "No", "Pending", x.human_review_required ? "Yes" : "No", ""]]; riskRow++; }
  validation.getRange(`A${row}:K${row}`).values = [[r.response_id, "Layer 1 preliminary evaluation", "Preliminary evaluation completed", "", "", "", "", "Pending", r.review_routing, "Yes", "No independent validation performed."]];
  preserveTargetedRouting(results, row, Boolean(r.score_metrics));
}
await book.recalculate();
await SpreadsheetFile.exportXlsx(book).then(blob => blob.save(outputPath));
