import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = process.argv[2] || "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const expected = {
  "Checklist": ["Dimension ID", "Dimension Name", "Subcategory ID", "Subcategory Name", "Subcategory Content", "Applicability", "Evidence IDs"],
  "Evidence Library": ["Dimension IDs", "Dimension Names", "Subcategory IDs", "Subcategory Names", "Subcategory Content", "Evidence ID", "Topic", "Country", "Issuing Organization", "Source Document Title", "Relevant Section or Page", "Key Evidence", "Source URL or File Path", "Verification Status", "Publication or Effective Date", "Last Verified Date", "Version and Notes"],
  "Checklist-Evidence Map": ["Subcategory ID", "Subcategory Name", "Evidence ID", "Topic", "Country", "Relationship", "Applicability", "Limitations"]
};
const get = name => wb.worksheets.getItem(name).getUsedRange().values;
const checklist = get("Checklist");
const evidence = get("Evidence Library");
const map = get("Checklist-Evidence Map");
const headerMatches = Object.fromEntries(Object.entries(expected).map(([sheet, header]) => {
  const observed = get(sheet)[0].slice(0, header.length);
  const trailingNonBlank = get(sheet)[0].slice(header.length).filter(value => value !== null && value !== "" && value !== undefined);
  return [sheet, JSON.stringify(observed) === JSON.stringify(header) && trailingNonBlank.length === 0];
}));
const cRows = checklist.slice(1).filter(r => r[2]);
const eRows = evidence.slice(1).filter(r => r[5]);
const mRows = map.slice(1).filter(r => r[0]);
const subIds = new Set(cRows.map(r => String(r[2])));
const evidenceIds = new Set(eRows.map(r => String(r[5])));
const checklistHeaders = checklist[0].filter(value => value !== null && value !== "" && value !== undefined);
const result = {
  headerMatches,
  activeSubcategories: cRows.length,
  uniqueSubcategories: subIds.size,
  dimensions: new Set(cRows.map(r => String(r[0]))).size,
  evidenceRecords: eRows.length,
  mappings: mRows.length,
  brokenMapSubcategories: mRows.filter(r => !subIds.has(String(r[0]))).length,
  brokenMapEvidence: mRows.filter(r => !evidenceIds.has(String(r[2]))).length,
  legacyChecklistColumns: checklistHeaders.filter(x => /^(Scenario ID|Checklist ID|Topic|Country|Checklist Content)$/.test(String(x))),
  oldApplicabilityMarkers: mRows.filter(r => /^(R1|R2|O)$/.test(String(r[6]))).length,
  bareLegacyDimensionIds: eRows.filter(r => /(^|;\s*)D[1-6](;|$)/.test(String(r[0]))).length
};
console.log(JSON.stringify(result));
if (Object.values(headerMatches).some(x => !x) || result.activeSubcategories !== result.uniqueSubcategories || result.brokenMapSubcategories || result.brokenMapEvidence || result.oldApplicabilityMarkers || result.bareLegacyDimensionIds) process.exitCode = 1;
