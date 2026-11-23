import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx";
const direct = new Set([
  "SUB-001|EVD-0018",
  "SUB-002|EVD-0062", "SUB-002|EVD-0060",
  "SUB-003|EVD-0020", "SUB-003|EVD-0061", "SUB-003|EVD-0038", "SUB-003|EVD-0016", "SUB-003|EVD-0017", "SUB-003|EVD-0018",
  "SUB-004|EVD-0061", "SUB-004|EVD-0062", "SUB-004|EVD-0059", "SUB-004|EVD-0060", "SUB-004|EVD-0038", "SUB-004|EVD-0016", "SUB-004|EVD-0018", "SUB-004|EVD-0040", "SUB-004|EVD-0019", "SUB-004|EVD-0054",
  "SUB-015|EVD-0009",
  "SUB-016|EVD-0008", "SUB-016|EVD-0046"
]);
const supporting = new Set([
  "SUB-007|EVD-0022", "SUB-007|EVD-0027",
  "SUB-010|EVD-0011", "SUB-010|EVD-0005", "SUB-010|EVD-0032", "SUB-010|EVD-0049",
  "SUB-012|EVD-0014", "SUB-012|EVD-0031", "SUB-012|EVD-0047", "SUB-012|EVD-0045",
  "SUB-013|EVD-0002", "SUB-013|EVD-0007", "SUB-013|EVD-0048", "SUB-013|EVD-0041",
  "SUB-014|EVD-0029", "SUB-014|EVD-0030", "SUB-014|EVD-0042",
  "SUB-015|EVD-0012", "SUB-015|EVD-0013", "SUB-015|EVD-0015", "SUB-015|EVD-0001", "SUB-015|EVD-0050",
  "SUB-016|EVD-0010"
]);
const background = new Set([
  "SUB-001|EVD-0053",
  "SUB-002|EVD-0057", "SUB-002|EVD-0056",
  "SUB-003|EVD-0051", "SUB-003|EVD-0058", "SUB-003|EVD-0055", "SUB-003|EVD-0053",
  "SUB-004|EVD-0056", "SUB-004|EVD-0053"
]);
const unresolved = new Set(["SUB-003|EVD-0052"]);

const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const mapWs = workbook.worksheets.getItem("Checklist-Evidence Map");
const mapRange = mapWs.getUsedRange();
const rows = mapRange.values;
const legacyKeys = rows.slice(1).filter(row => row[5] === "Legacy template relation").map(row => `${row[0]}|${row[2]}`);
const classificationKeys = new Set([...direct, ...supporting, ...background, ...unresolved]);
if (legacyKeys.length !== 55) throw new Error(`Expected 55 legacy relationships, found ${legacyKeys.length}.`);
if (legacyKeys.some(key => !classificationKeys.has(key)) || classificationKeys.size !== legacyKeys.length) throw new Error("Classification list does not match the complete legacy relationship set.");

const before = rows.map(row => [...row]);
for (let i = 1; i < rows.length; i++) {
  const row = rows[i];
  const key = `${row[0]}|${row[2]}`;
  if (direct.has(key)) row[5] = "DIRECT SCORING";
  if (supporting.has(key)) row[5] = "SUPPORTING CONTEXT";
  if (background.has(key)) row[5] = "BACKGROUND ONLY";
  if (unresolved.has(key)) row[7] = `${row[7]} Human review required: official 2018 source is verified, but current applicability has not been confirmed; do not approve for direct scoring.`.trim();
}
const changed = [];
for (let r = 0; r < rows.length; r++) for (let c = 0; c < rows[r].length; c++) if (rows[r][c] !== before[r][c]) changed.push({ row:r + 1, column:c + 1, before:before[r][c], after:rows[r][c] });
if (changed.some(change => change.column !== 6 && !(change.column === 8 && change.row === rows.findIndex(row => `${row[0]}|${row[2]}` === "SUB-003|EVD-0052") + 1))) throw new Error(`Unexpected cell update: ${JSON.stringify(changed)}`);
if (changed.filter(change => change.column === 6).length !== 54) throw new Error(`Expected 54 relationship changes, found ${changed.filter(change => change.column === 6).length}.`);

mapRange.values = rows;
workbook.recalculate();
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(path);
console.log(JSON.stringify({ reviewed:legacyKeys.length, direct:direct.size, supporting:supporting.size, background:background.size, unresolved:unresolved.size, changedCells:changed.length }));
