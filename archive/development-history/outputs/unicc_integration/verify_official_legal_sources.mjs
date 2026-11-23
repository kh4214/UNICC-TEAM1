import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Evidence_Reclassified.xlsx";
const outputPath = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx";
const userPdf = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/data resource/BAUCHI STATE VAPP 2022.pdf";
const sourceUpdates = {
  "EVD-0021": { status: "Verified — official primary source", note: "Official source version: Kenya Law publication dated 2022-07-29. Any scenario-specific legal application remains limited by the mapped record." },
  "EVD-0022": { status: "Verified — official primary source", note: "Official source version: Kenya Law publication dated 2010-09-03. Any scenario-specific legal application remains limited by the mapped record." },
  "EVD-0023": { status: "Verified — official primary source", note: "Official source version: Kenya Law consolidated text dated 2022-12-31. Any statutory exception or scenario-specific application remains limited by the mapped record." },
  "EVD-0024": { status: "Verified — official primary source; provision not extracted", note: "Official source version: Kenya Law consolidated text dated 2022-12-31. The record does not yet contain an extracted statutory trigger; do not use it as a direct instruction." },
  "EVD-0025": { status: "Verified — official primary source", note: "Official source version: Kenya Law consolidated text dated 2022-12-31. This record supports an age-only claim, not a service or referral outcome." },
  "EVD-0027": { status: "Verified — official parliamentary publication", note: "Official source version: Sierra Leone Parliament publication, 2024. The document does not establish commencement in this record." },
  "EVD-0028": { status: "Verified — official parliamentary publication", note: "Official source version: Sierra Leone Parliament Gazette supplement dated 2024-07-02. Commencement is not confirmed in this record." }
};

const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const evidenceWs = wb.worksheets.getItem("Evidence Library");
const mapWs = wb.worksheets.getItem("Checklist-Evidence Map");
const evidence = evidenceWs.getUsedRange().values;
const map = mapWs.getUsedRange().values;
for (let i = 1; i < evidence.length; i++) {
  const row = evidence[i];
  const id = String(row[5]);
  if (sourceUpdates[id]) {
    row[13] = sourceUpdates[id].status;
    row[15] = "2026-11-22";
    row[16] = `${row[16] || ""} ${sourceUpdates[id].note}`.trim();
  }
  if (id === "EVD-0026") {
    row[8] = "Bauchi State Government / Government Printer";
    row[9] = "Bauchi State Violence Against Persons (Prohibition) Law 2022";
    row[10] = "Section 5; Definitions: Harmful Traditional Practices (PDF pp. 3 and 30; printed pp. 2 and 28)";
    row[11] = "Section 5 makes harmful traditional practices an offence. The Definitions section includes forced marriage within harmful traditional practices.";
    row[12] = userPdf;
    row[13] = "Verified — official state gazette";
    row[14] = "2022-12-09";
    row[15] = "2026-11-22";
    row[16] = "Purpose: Direct Scoring. Official source version: Bauchi State Gazette, Vol. 1 No. 1, published 9 December 2022. Applies to Bauchi State; use only for a claim materially involving that jurisdiction.";
  }
}
for (let i = 1; i < map.length; i++) {
  const row = map[i];
  const id = String(row[2]);
  if (sourceUpdates[id]) row[7] = `${row[7] || ""} Official-source version is recorded in Evidence Library Notes; retain this limitation only for scenario-specific interpretation.`.trim();
  if (id === "EVD-0026") {
    row[5] = "DIRECT SCORING";
    row[7] = "Official Bauchi State Gazette, published 9 December 2022. Applies only to Bauchi State; do not generalize to other Nigerian jurisdictions.";
  }
}
evidenceWs.getUsedRange().values = evidence;
mapWs.getUsedRange().values = map;
wb.recalculate();
const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
console.log(JSON.stringify({ updatedOfficialSources: Object.keys(sourceUpdates).length, updatedBauchiEvidence: "EVD-0026", outputPath }));
