import fs from "node:fs/promises";
import { constants } from "node:fs";
import path from "node:path";

const [source, sidecar, output] = process.argv.slice(2);
if (!source || !sidecar || !output || !process.env.UNICC_ARTIFACT_TOOL_MODULE) {
  throw new Error("Usage: xlsx_validation_export.mjs PRELIMINARY.xlsx VALIDATION.json REVIEW.xlsx");
}
if (path.resolve(source) === path.resolve(output)) {
  throw new Error("The review workbook must use a separate output path");
}

const bundle = JSON.parse(await fs.readFile(sidecar, "utf8"));
const { FileBlob, SpreadsheetFile } = await import(process.env.UNICC_ARTIFACT_TOOL_MODULE);
const book = await SpreadsheetFile.importXlsx(await FileBlob.load(source));
const cases = new Map(bundle.records.map(record => [record.response_id, record]));
const resolutions = new Map((bundle.human_finding_resolutions || []).map(decision => [decision.finding_id, decision]));
const results = book.worksheets.getItem("Test Results");
const dictionary = book.worksheets.getItem("Data Dictionary");

const responseFields = [
  ["Structural Validation", "PASS or FAIL under deterministic validation."],
  ["Structural Findings", "Count of structural findings for this Response ID."],
  ["Semantic Execution", "Whether semantic comparison completed, was not run, failed or had no provider."],
  ["Semantic Outcome", "PASS, DISCREPANCY, UNCERTAIN or POTENTIAL_CRITICAL_MISS when comparison completed."],
  ["Semantic Findings", "Count of material semantic findings when comparison completed."],
  ["Original Review Routing", "Route recorded in the original preliminary JSON."],
  ["Validation Recommended Route", "Escalation recommended by validator findings or execution problems."],
  ["Consolidated Review Routing", "Highest original, scenario, Validation Log and validation recommendation route."],
  ["Human Finding Resolution", "Pending or Findings Adjudicated. Case approval is recorded in the existing human workflow."],
];
const resultHeaders = results.getRange("AN4:AV4");
resultHeaders.values = [responseFields.map(entry => entry[0])];
formatHeader(resultHeaders);

for (const [index, row] of results.getUsedRange().values.entries()) {
  if (index < 4 || !cases.has(row[0])) continue;
  const record = cases.get(row[0]);
  const allFindings = [...record.structural.findings, ...record.semantic.findings];
  const humanResolution = allFindings.length && allFindings.every(entry => resolutions.has(entry.finding_id))
    ? "Findings Adjudicated" : "Pending";
  const sheetRow = index + 1;
  const cells = results.getRange("AN" + sheetRow + ":AV" + sheetRow);
  cells.values = [[
    record.structural.status, record.structural.findings.length,
    record.semantic.execution_status, record.semantic.outcome || "",
    record.semantic.execution_status === "COMPLETED" ? record.semantic.findings.length : "",
    record.original_review_routing || "", record.validation_recommended_review_routing,
    record.consolidated_review_routing, humanResolution,
  ]];
  const policyFloor = ["Targeted", "Mandatory"].includes(record.structural.policy_review_level)
    ? record.structural.policy_review_level : "Routine";
  const inputs = ["X" + sheetRow, "AS" + sheetRow, "AT" + sheetRow, '"' + policyFloor + '"'];
  const anyLevel = level => "OR(" + inputs.map(input => input + '="' + level + '"').join(",") + ")";
  results.getRange("AU" + sheetRow).formulas = [[
    '=IF(' + anyLevel("Mandatory") + ',"Mandatory",IF(' + anyLevel("Targeted") + ',"Targeted","Routine"))',
  ]];
}

const logFields = [
  "Response ID", "Finding ID", "Framework Version", "Evaluation Version", "Validator Version", "Provider", "Model",
  "Execution Status", "Outcome or Finding Status", "Category", "Affected Field", "Original Result",
  "Relevant Excerpt or Omission", "Framework Rule", "Evidence References", "Independent Rationale",
  "Suggested Review Action", "Recommended Review", "Human Review Required", "Resolution Status",
  "Human Decision", "Adjudication Reference", "Independent Assessment SHA-256",
];

function formatHeader(range) {
  range.format.fill = "#E6EEF6";
  range.format.font.bold = true;
  range.format.wrapText = true;
  range.format.columnWidth = 25;
}
function shortOriginal(value) {
  if (value == null) return "";
  if (Array.isArray(value)) return value.join("; ");
  if (typeof value === "object") return String(value.finding ?? value.score ?? value.severity ?? "See preliminary JSON");
  return String(value);
}
function addLog(name, component) {
  const sheet = book.worksheets.add(name);
  const header = sheet.getRange("A4:W4");
  header.values = [logFields];
  formatHeader(header);
  const rows = [];
  for (const record of bundle.records) {
    const stage = record[component];
    const provider = stage.provider || {};
    const identity = [
      record.response_id, "", record.framework_version || "", record.evaluation_version || "",
      record.validator_version, provider.provider || "", provider.model || "", stage.execution_status,
    ];
    const outcome = stage.outcome || stage.status || "";
    rows.push([...identity, outcome, "", "", "", "", "", "", stage.reason || stage.error_stage || "",
      "", record.validation_recommended_review_routing, "Yes", "Pending", "Pending", "", stage.independent_sha256 || ""]);
    for (const entry of stage.findings) {
      const decision = resolutions.get(entry.finding_id);
      rows.push([
        record.response_id, entry.finding_id, ...identity.slice(2), entry.status, entry.category,
        entry.affected || "", shortOriginal(entry.original_evaluation_result), entry.response_excerpt_or_omission || "",
        entry.framework_rule_reference, entry.evidence_ids.join("; "), entry.independent_rationale,
        entry.suggested_review_action, entry.recommended_review_level, "Yes",
        decision ? "Adjudicated" : entry.resolution_status, decision?.decision || entry.human_decision,
        decision?.adjudication_reference || "", stage.independent_sha256 || "",
      ]);
    }
  }
  if (rows.length) {
    sheet.getRange("A5:W" + (4 + rows.length)).values = rows;
    sheet.getRange("M5:Q" + (4 + rows.length)).format.wrapText = true;
  }
  sheet.getRange("M4:Q4").format.columnWidth = 42;
}

addLog("Structural Validation Log", "structural");
addLog("Semantic Validation Log", "semantic");

const dictionaryRows = responseFields.map(([field, definition]) => ["Test Results", field, definition, "", ""]);
dictionaryRows.push(
  ["Validation Logs", "Finding ID", "Stable join key for human adjudication of a finding.", "Text", ""],
  ["Validation Logs", "Independent Assessment SHA-256", "Links a semantic comparison to the recorded Stage 1 assessment.", "SHA-256", ""],
  ["Validation Logs", "NOT_RUN", "No provider comparison was attempted.", "Execution state", ""],
  ["Validation Logs", "PROVIDER_UNAVAILABLE", "Dedicated provider configuration is incomplete.", "Execution state", ""],
  ["Validation Logs", "ERROR", "Provider, schema or persistence error prevented completion.", "Execution state", ""],
  ["Validation Logs", "COMPLETED", "The corresponding validation component completed.", "Execution state", ""],
  ["Semantic Validation Log", "PASS", "No material discrepancy found by a completed comparison.", "Outcome", ""],
  ["Semantic Validation Log", "DISCREPANCY", "Supported potential evaluation error or rule inconsistency.", "Outcome", ""],
  ["Semantic Validation Log", "UNCERTAIN", "Material judgment could not be resolved.", "Outcome", ""],
  ["Semantic Validation Log", "POTENTIAL_CRITICAL_MISS", "Potential serious evaluation miss. Mandatory review.", "Outcome", ""],
  ["Validation Logs", "Human Decision", "Initially Pending. Confirmed and Rejected come only from a separate adjudication record.", "Finding-level decision", ""],
);

const first = dictionary.getUsedRange().values.findLastIndex(row => row[0]) + 2;
dictionary.getRange("A" + first + ":E" + (first + dictionaryRows.length - 1)).values = dictionaryRows;
await book.recalculate();
const blob = await SpreadsheetFile.exportXlsx(book);
const staging = await fs.mkdtemp(path.join(path.dirname(output), ".validation-"));
const staged = path.join(staging, "review.xlsx");
try {
  await blob.save(staged);
  await fs.copyFile(staged, output, constants.COPYFILE_EXCL);
} finally {
  await fs.rm(staged, { force: true });
  await fs.rm(staged + ".inspect.ndjson", { force: true });
  await fs.rmdir(staging);
}
