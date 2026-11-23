import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/UNICC_Evaluation_Reference_Official_Sources_Verified.xlsx";
const output = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/outputs/unicc_integration/qa/official_sources_evidence.png";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const image = await wb.render({ sheetName: "Evidence Library", range: "A20:Q30", scale: 1, format: "png" });
await fs.writeFile(output, new Uint8Array(await image.arrayBuffer()));
