import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const sheet = wb.worksheets.getItem("Checklist");
// Legacy columns H:K were left behind by the prior value-only transformation.
// Clear both their content and formatting so the active worksheet contains only A:G.
sheet.getRange("H1:K25").clear({ applyTo: "all" });
wb.recalculate();
const out = await SpreadsheetFile.exportXlsx(wb);
await out.save(path);
console.log(JSON.stringify({ headers: wb.worksheets.getItem("Checklist").getUsedRange().values[0] }));
