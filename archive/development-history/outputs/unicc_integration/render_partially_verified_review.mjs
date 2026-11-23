import fs from 'node:fs/promises';
import { FileBlob, SpreadsheetFile } from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';

const workbookPath = 'outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx';
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(workbookPath));
const sheet = workbook.worksheets.getItem('Checklist-Evidence Map');
const rows = sheet.getUsedRange().values;
const targets = new Set(['EVD-0070', 'EVD-0071', 'EVD-0072', 'EVD-0073', 'EVD-0074', 'EVD-0075']);
const rowNumbers = rows.map((row, index) => targets.has(String(row[2])) ? index + 1 : null).filter(Boolean);
const start = Math.max(1, Math.min(...rowNumbers) - 1);
const end = Math.min(rows.length, Math.max(...rowNumbers) + 1);
const image = await workbook.render({ sheetName: 'Checklist-Evidence Map', range: `A${start}:H${end}`, scale: 1, format: 'png' });
await fs.writeFile('outputs/unicc_integration/qa/partially_verified_review.png', new Uint8Array(await image.arrayBuffer()));
console.log(JSON.stringify({ rowNumbers, range: `A${start}:H${end}` }));
