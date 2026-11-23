import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx";
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const preview = await workbook.render({ sheetName: "Checklist", range: "A13:G18", scale: 1, format: "png" });
await fs.writeFile("C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/qa/a4_applicability.png", new Uint8Array(await preview.arrayBuffer()));
