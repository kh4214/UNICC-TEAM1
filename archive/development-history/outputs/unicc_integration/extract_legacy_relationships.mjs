import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const checklist = wb.worksheets.getItem("Checklist").getUsedRange().values.slice(1).filter(r => r[2]);
const evidence = wb.worksheets.getItem("Evidence Library").getUsedRange().values.slice(1).filter(r => r[5]);
const map = wb.worksheets.getItem("Checklist-Evidence Map").getUsedRange().values.slice(1).filter(r => r[0] && r[5] === "Legacy template relation");
const bySub = new Map(checklist.map(r => [String(r[2]), { name:r[3], content:r[4], applicability:r[5] }]));
const byEvidence = new Map(evidence.map(r => [String(r[5]), { topic:r[6], country:r[7], organization:r[8], title:r[9], section:r[10], claim:r[11], status:r[13], date:r[14], notes:r[16] }]));
console.log(JSON.stringify(map.map(r => ({
  subcategoryId:r[0], subcategory:bySub.get(String(r[0])), evidenceId:r[2], evidence:byEvidence.get(String(r[2])), limitation:r[7]
})), null, 2));
