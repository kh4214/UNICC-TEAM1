import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const image = await wb.render({ sheetName: "Checklist-Evidence Map", range: "A1:H20", scale: 1, format: "png" });
await fs.writeFile("C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/qa/legacy_cleanup_map.png", new Uint8Array(await image.arrayBuffer()));
