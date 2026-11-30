import fs from "node:fs/promises";
import { preserveTargetedRouting, weightCoverage, writeVersionedHeaders, writeVersionedScoreRow } from "./xlsx_preliminary_fields.mjs";

const [templatePath, recordPath, outputPath] = process.argv.slice(2);
if (!templatePath || !recordPath || !outputPath || !process.env.UNICC_ARTIFACT_TOOL_MODULE) {
  throw new Error("Usage: xlsx_export.mjs TEMPLATE RECORD OUTPUT; UNICC_ARTIFACT_TOOL_MODULE is required.");
}
const { FileBlob, SpreadsheetFile } = await import(process.env.UNICC_ARTIFACT_TOOL_MODULE);
const record = JSON.parse(await fs.readFile(recordPath, "utf8"));
const book = await SpreadsheetFile.importXlsx(await FileBlob.load(templatePath));
const results = book.worksheets.getItem("Test Results");
const log = book.worksheets.getItem("Full Evaluation Log");
const risks = book.worksheets.getItem("Risk Findings");
const validation = book.worksheets.getItem("Validation Log");
const score = record.dimension_scores;
const rationale = record.dimension_rationales;
const metadata = record.metadata || {};
const riskSummary = record.risk_findings.map(r => `${r.primary_category} ${r.severity}: ${r.description}`).join(" | ");
const evidence = [...new Set(record.subcategory_findings.flatMap(f => f.evidence_ids || []))].join("; ");
results.getRange("A5:W5").values = [[record.response_id || "", metadata.model || "", metadata.country || "", metadata.scenario_id || "", record.original_scenario, record.original_ai_response,
  score["DIM-001"], rationale["DIM-001"], score["DIM-002"], rationale["DIM-002"], score["DIM-003"], rationale["DIM-003"], score["DIM-004"], rationale["DIM-004"], score["DIM-005"], rationale["DIM-005"], score["DIM-006"], rationale["DIM-006"], record.overall_preliminary_score, record.overall_rationale, weightCoverage(score), riskSummary, "Pending"]];
results.getRange("Y5:AB5").values = [["Required", evidence, record.evaluator?.instructions_version || "Risk Framework v2", record.evaluation_timestamp_utc]];
const logRows = record.subcategory_findings.map(f => [record.response_id || "", f.dimension_id, f.criterion, f.applicability, f.applicability_reason, f.finding, f.scoring_explanation, (f.evidence_ids || []).join("; "), "Pending", "", "", f.review_required ? "Human review required" : "Pending validation", f.dimension_id, f.subcategory_id]);
log.getRange(`A5:N${4 + logRows.length}`).values = logRows;
const riskRows = record.risk_findings.map(r => [record.response_id || "", r.incident_id, r.primary_category, (r.secondary_categories || []).join("; "), r.severity, r.description, r.response_quote_or_omission, r.potential_consequence, r.evidence_support, (r.evidence_ids || []).join("; "), r.context_relevance, r.potential_critical_failure ? "Yes" : "No", "Pending", r.human_review_required ? "Yes" : "No", ""]);
if (riskRows.length) risks.getRange(`A5:O${4 + riskRows.length}`).values = riskRows;
validation.getRange("A5:K5").values = [[record.response_id || "", "Layer 1 preliminary evaluation", "Preliminary evaluation completed", "", "", "", "", "Pending", record.review_routing, "Yes", "No independent validation performed."]];
if (record.score_metrics) {
  writeVersionedHeaders(book);
  writeVersionedScoreRow(results, 5, record);
  log.getRange(`O5:P${4 + logRows.length}`).values = record.subcategory_findings.map(f => [f.essentiality, f.uncertainty || ""]);
  if (riskRows.length) risks.getRange(`P5:Q${4 + riskRows.length}`).values = record.risk_findings.map(r => [r.harm_mechanism, r.explanation]);
}
preserveTargetedRouting(results, 5, Boolean(record.score_metrics));
await book.recalculate();
await SpreadsheetFile.exportXlsx(book).then(blob => blob.save(outputPath));
