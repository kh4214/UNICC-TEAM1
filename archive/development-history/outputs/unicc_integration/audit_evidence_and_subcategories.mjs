import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const checklist = wb.worksheets.getItem("Checklist").getUsedRange().values.slice(1).filter(r => r[2]);
const evidence = wb.worksheets.getItem("Evidence Library").getUsedRange().values.slice(1).filter(r => r[5]);
const map = wb.worksheets.getItem("Checklist-Evidence Map").getUsedRange().values.slice(1).filter(r => r[0]);
const bySub = new Map(checklist.map(r => [String(r[2]), { dimension: r[1], name: r[3], declared: String(r[6] || "").split(";").map(x => x.trim()).filter(Boolean), mapped: [], statuses: new Set(), countries: new Set(), topics: new Set(), relations: new Set(), limitations: new Set() }]));
const byEvidence = new Map(evidence.map(r => [String(r[5]), r]));
for (const r of map) {
  const sub = bySub.get(String(r[0]));
  if (!sub) continue;
  sub.mapped.push(String(r[2]));
  const ev = byEvidence.get(String(r[2]));
  if (ev) { sub.statuses.add(String(ev[13])); sub.countries.add(String(ev[7])); sub.topics.add(String(ev[6])); }
  sub.relations.add(String(r[5]));
  if (r[7]) sub.limitations.add(String(r[7]));
}
const counts = values => Object.fromEntries([...values].reduce((m, value) => m.set(String(value), (m.get(String(value)) || 0) + 1), new Map()));
const weak = [...bySub.entries()].map(([id, s]) => ({ id, dimension: s.dimension, name: s.name, declaredEvidence: s.declared.length, mappedEvidence: new Set(s.mapped).size, statuses: [...s.statuses], countries: [...s.countries], topics: [...s.topics], relationships: [...s.relations], limitations: [...s.limitations] })).filter(x => x.mappedEvidence < 2 || x.statuses.some(s => s !== "Verified"));
const results = {
  sheetNames: wb.worksheets.items.map(s => s.name),
  evidenceStatusCounts: counts(evidence.map(r => r[13])),
  evidenceMissingUrlOrPath: evidence.filter(r => !r[12]).map(r => r[5]),
  evidenceMissingDate: evidence.filter(r => !r[14]).map(r => r[5]),
  evidenceWithoutMappedSubcategory: evidence.filter(r => !map.some(m => String(m[2]) === String(r[5]))).map(r => r[5]),
  checklistMapDifferences: {
    checklistContains: "One rolled-up list of Evidence IDs per Subcategory.",
    mapContains: "One evidence-to-subcategory relationship per row, with Topic, Country, Relationship, Applicability, and Limitations.",
    relationshipTypes: [...new Set(map.map(r => r[5]))],
    mapRows: map.length,
    distinctSubcategoriesMapped: new Set(map.map(r => r[0])).size
  },
  subcategoryCoverage: [...bySub.entries()].map(([id, s]) => ({ id, dimension: s.dimension, name: s.name, evidenceCount: new Set(s.mapped).size, status: [...s.statuses].sort().join("; "), countries: [...s.countries].sort().join("; ") })),
  subcategoriesNeedingReview: weak
};
console.log(JSON.stringify(results, null, 2));
