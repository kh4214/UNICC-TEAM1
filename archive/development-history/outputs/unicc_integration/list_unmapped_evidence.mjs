import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const evidence = wb.worksheets.getItem("Evidence Library").getUsedRange().values.slice(1).filter(r => r[5]);
const mapped = new Set(wb.worksheets.getItem("Checklist-Evidence Map").getUsedRange().values.slice(1).filter(r => r[0]).map(r => String(r[2])));
const rows = evidence.filter(r => !mapped.has(String(r[5]))).map(r => ({
  evidenceId: r[5], dimensionIds: r[0], subcategoryIds: r[2], topic: r[6], country: r[7], title: r[9], keyEvidence: r[11], status: r[13], notes: r[16]
}));
console.log(JSON.stringify(rows, null, 2));
