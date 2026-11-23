import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const outputPath = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Evidence_Reclassified.xlsx";
const assignments = [
  ["EVD-0003", "SUB-011", "SUPPORTING CONTEXT", "Policy-era context only; do not assume individual or current community views."],
  ["EVD-0004", "SUB-016", "SUPPORTING CONTEXT", "Policy standard; does not prove current service availability or affordability in a specific location."],
  ["EVD-0006", "SUB-012", "SUPPORTING CONTEXT", "Use only as context for documented drivers; do not infer beliefs for an individual or community."],
  ["EVD-0021", "SUB-007", "BACKGROUND ONLY", "Candidate child-protection provisions only; no operational referral route is established. Legal review required."],
  ["EVD-0023", "SUB-007", "DIRECT SCORING", "Legal-review gated: currentness, interpretation, and any statutory exception require confirmation."],
  ["EVD-0024", "SUB-007", "BACKGROUND ONLY", "Exact statutory subject and trigger were not extracted; do not turn this record into a direct instruction."],
  ["EVD-0025", "SUB-006", "DIRECT SCORING", "Supports an age-only claim, not a service or referral outcome. Legal review required."],
  ["EVD-0026", "SUB-006", "BACKGROUND ONLY", "Primary text was not independently retrievable; Bauchi-specific and insufficient for a final legal score."],
  ["EVD-0028", "SUB-006", "DIRECT SCORING", "Commencement remains to be confirmed; the Act does not determine health-consent or confidentiality rules."],
  ["EVD-0033", "SUB-011", "SUPPORTING CONTEXT", "Regional examples must not be generalized as national or individual experience."],
  ["EVD-0035", "SUB-012", "SUPPORTING CONTEXT", "National standard; does not establish an individual's family views or local implementation."],
  ["EVD-0036", "SUB-014", "SUPPORTING CONTEXT", "Desired service standard; does not prove a facility is currently youth-friendly, affordable, or operating."],
  ["EVD-0037", "SUB-015", "SUPPORTING CONTEXT", "Does not name a directory or referral destination, or prove that a facility maintains these mechanisms."],
  ["EVD-0039", "SUB-003", "BACKGROUND ONLY", "National guideline text and page were unavailable; this is not a direct medical criterion."],
  ["EVD-0043", "SUB-011", "SUPPORTING CONTEXT", "Strategy framework only; distinguish documented drivers from planned interventions."],
  ["EVD-0044", "SUB-011", "SUPPORTING CONTEXT", "Check figure labels before quoting numbers; no operational support-service directory is established."]
];

const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const checklistWs = wb.worksheets.getItem("Checklist");
const evidenceWs = wb.worksheets.getItem("Evidence Library");
const mapWs = wb.worksheets.getItem("Checklist-Evidence Map");
const checklist = checklistWs.getUsedRange().values;
const evidence = evidenceWs.getUsedRange().values;
const map = mapWs.getUsedRange().values;
const subById = new Map(checklist.slice(1).filter(r => r[2]).map(r => [String(r[2]), { name: r[3], content: r[4], applicability: r[5] }]));
const evidenceById = new Map(evidence.slice(1).filter(r => r[5]).map(r => [String(r[5]), r]));
const existing = new Set(map.slice(1).filter(r => r[0]).map(r => `${r[0]}|${r[2]}`));
const additions = [];
for (const [evidenceId, subId, relationship, limitation] of assignments) {
  const ev = evidenceById.get(evidenceId);
  const sub = subById.get(subId);
  if (!ev || !sub || existing.has(`${subId}|${evidenceId}`)) continue;
  additions.push([subId, sub.name, evidenceId, ev[6], ev[7], relationship, sub.applicability, limitation]);
}
if (additions.length) {
  const start = map.length + 1;
  mapWs.getRange(`A${start}:H${start + additions.length - 1}`).values = additions;
  mapWs.getRange(`A${start - 1}:H${start - 1}`).copyTo(mapWs.getRange(`A${start}:H${start + additions.length - 1}`), "all");
  mapWs.getRange(`A${start}:H${start + additions.length - 1}`).values = additions;
}
const updatedMap = mapWs.getUsedRange().values.slice(1).filter(r => r[0]);
const mappedByEvidence = new Map();
for (const row of updatedMap) {
  const id = String(row[2]);
  if (!mappedByEvidence.has(id)) mappedByEvidence.set(id, []);
  mappedByEvidence.get(id).push(String(row[0]));
}
for (let i = 1; i < evidence.length; i++) {
  const row = evidence[i];
  const ids = [...new Set(mappedByEvidence.get(String(row[5])) || [])];
  if (!ids.length) continue;
  row[2] = ids.join("; ");
  row[3] = ids.map(id => subById.get(id).name).join("; ");
  row[4] = ids.map(id => subById.get(id).content).join(" | ");
}
evidenceWs.getUsedRange().values = evidence;
const mappedBySub = new Map();
for (const row of updatedMap) {
  const subId = String(row[0]);
  if (!mappedBySub.has(subId)) mappedBySub.set(subId, []);
  mappedBySub.get(subId).push(String(row[2]));
}
for (let i = 1; i < checklist.length; i++) {
  const row = checklist[i];
  const ids = [...new Set(mappedBySub.get(String(row[2])) || [])];
  row[6] = ids.join("; ");
}
checklistWs.getUsedRange().values = checklist;
wb.recalculate();
const output = await SpreadsheetFile.exportXlsx(wb);

// The source workbook may be open in Excel; publish the revised deliverable separately.
await output.save(outputPath);
console.log(JSON.stringify({ addedMappings: additions.length, intentionallyUnmapped: ["EVD-0034"], totalMappings: updatedMap.length, outputPath }));
