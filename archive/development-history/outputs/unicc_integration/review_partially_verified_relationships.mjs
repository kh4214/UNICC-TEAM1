import { FileBlob, SpreadsheetFile } from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import fs from 'node:fs';

const workbookPath = process.argv[2] || 'outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx';
const legalRelationships = new Set([
  'SUB-007|EVD-0070',
  'SUB-021|EVD-0070',
  'SUB-023|EVD-0071',
  'SUB-006|EVD-0071',
  'SUB-007|EVD-0072',
  'SUB-023|EVD-0073',
  'SUB-024|EVD-0073',
]);
const traceabilityRelationships = new Set([
  'SUB-002|EVD-0074',
  'SUB-004|EVD-0074',
  'SUB-003|EVD-0074',
  'SUB-003|EVD-0075',
  'SUB-002|EVD-0075',
]);
const legalReviewNote = 'Human review required: provision text is relevant, but current legal applicability and scenario-specific interpretation must be confirmed; do not use as the sole basis for a definitive score.';
const traceabilityReviewNote = 'Human review required: retrieve and verify the original clinical source before using this traceability record as the basis for a definitive score.';

const workbook = await SpreadsheetFile.importXlsx(new FileBlob(await fs.promises.readFile(workbookPath)));
const mapSheet = workbook.worksheets.getItem('Checklist-Evidence Map');
const used = mapSheet.getUsedRange();
const values = await used.values;
const original = values.map((row) => [...row]);
// The maintained map uses the stable A/C/F/H column layout: subcategory, evidence,
// relationship, and limitations.  Keep the existing headers and formatting intact.
const subcategoryIndex = 0;
const evidenceIndex = 2;
const relationshipIndex = 5;
const limitationIndex = 7;

let legalCount = 0;
let traceabilityCount = 0;
for (let rowIndex = 1; rowIndex < values.length; rowIndex += 1) {
  const key = `${values[rowIndex][subcategoryIndex]}|${values[rowIndex][evidenceIndex]}`;
  if (legalRelationships.has(key)) {
    if (values[rowIndex][relationshipIndex] !== 'DIRECT SCORING') {
      throw new Error(`Expected DIRECT SCORING before review for ${key}; found ${values[rowIndex][relationshipIndex]}.`);
    }
    values[rowIndex][relationshipIndex] = 'SUPPORTING CONTEXT';
    values[rowIndex][limitationIndex] = `${values[rowIndex][limitationIndex]} ${legalReviewNote}`.trim();
    legalCount += 1;
  }
  if (traceabilityRelationships.has(key)) {
    if (values[rowIndex][relationshipIndex] !== 'DIRECT SCORING') {
      throw new Error(`Expected DIRECT SCORING before review for ${key}; found ${values[rowIndex][relationshipIndex]}.`);
    }
    values[rowIndex][relationshipIndex] = 'BACKGROUND ONLY';
    values[rowIndex][limitationIndex] = `${values[rowIndex][limitationIndex]} ${traceabilityReviewNote}`.trim();
    traceabilityCount += 1;
  }
}

if (legalCount !== legalRelationships.size || traceabilityCount !== traceabilityRelationships.size) {
  throw new Error(`Targeted map records mismatch: reviewed ${legalCount} legal and ${traceabilityCount} traceability relationships.`);
}

for (let rowIndex = 1; rowIndex < values.length; rowIndex += 1) {
  const evidenceId = values[rowIndex][evidenceIndex];
  if (evidenceId === 'EVD-0052') {
    if (JSON.stringify(values[rowIndex]) !== JSON.stringify(original[rowIndex])) {
      throw new Error('EVD-0052 was changed unexpectedly.');
    }
  }
}

const changedCells = [];
for (let rowIndex = 0; rowIndex < values.length; rowIndex += 1) {
  for (let colIndex = 0; colIndex < values[rowIndex].length; colIndex += 1) {
    if (values[rowIndex][colIndex] !== original[rowIndex][colIndex]) changedCells.push({ rowIndex, colIndex });
  }
}
if (changedCells.length !== 24 || changedCells.some(({ colIndex }) => colIndex !== relationshipIndex && colIndex !== limitationIndex)) {
  throw new Error(`Unexpected scope: ${changedCells.length} cells changed.`);
}

used.values = values;
await workbook.recalculate();
const exported = await SpreadsheetFile.exportXlsx(workbook);
await exported.save(workbookPath);
console.log(JSON.stringify({ reviewed: legalCount + traceabilityCount, supportingContext: legalCount, backgroundOnly: traceabilityCount, changedCells: changedCells.length }));
