import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Evidence_Reclassified.xlsx";
const outDir = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/qa";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
for (const [sheetName, range, name] of [["Checklist", "A1:G25", "reclassified_checklist"], ["Evidence Library", "A1:Q14", "reclassified_evidence"], ["Checklist-Evidence Map", "A1:H25", "reclassified_map"]]) {
  const image = await wb.render({ sheetName, range, scale: 1, format: "png" });
  await fs.writeFile(`${outDir}/${name}.png`, new Uint8Array(await image.arrayBuffer()));
}
