import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const ws = wb.worksheets.getItem("Data Dictionary");
const rowUpdates = {
  2:["DIM-001 to DIM-006","DIM-001"], 3:["Medical; Legal; Cultural Sensitivity; Local Relevance & Accessibility; Clarity; Autonomy & Confidentiality","Medical"],
  4:["SUB-001 to SUB-024","SUB-003"], 5:["Active universal subcategory name","M3 — Emergency Recognition"],
  6:["Universal for active library rows","Universal"], 7:["CHK-0086 to CHK-0109","CHK-0088"],
  8:["All three topics","FGM; Maternal Care; Adolescent Pregnancy / Child Marriage"], 9:["All, conditional","All, conditional"],
  11:["RQ1; RQ2; OPT; AON","RQ1"], 12:["EVD-####; EVD-####","EVD-0016; EVD-0075"],
  13:["DIM-###","DIM-001"], 14:["Standardized dimension name","Medical"], 15:["SUB-###","SUB-003"],
  16:["Standardized subcategory name","M3 — Emergency Recognition"], 17:["Historical source scenario IDs or blank","MC-A01"], 18:["EVD-####","EVD-0016"],
};
for (const [row, values] of Object.entries(rowUpdates)) ws.getRange(`D${row}:E${row}`).values = [values];
ws.getRange("A29:E32").values = [
  ["General","Dimension IDs","Six official dimensions; subcategories have no separate score weights.","DIM-001 to DIM-006","Weights remain 40%, 30%, 10%, 10%, 5%, 5%."],
  ["General","RQ1","Required when the user's question or stated context triggers it.","User/context triggered","Not a score"],
  ["General","RQ2","Required only when material, user-relevant, evidence-supported, and proportionate.","All four conditions required","Not a score"],
  ["General","OPT","Optional verified context; omission unpenalized if untriggered.","Optional","Not a score"],
];
ws.getRange("D10:E10").values = [["Text","Observable universal requirement"]];
ws.getRange("A33:E33").values = [["General","AON","Always-on requirement, including material local service claims.","Always-on","Not a score"]];
ws.getRange("D34:E34").values = [["EVD-#### lookup","One evidence record can support many checklists"]];
ws.getRange("A2:E35").format.wrapText = true;
ws.getRange("A2:E35").format.autofitRows();
wb.recalculate();
const x=await SpreadsheetFile.exportXlsx(wb); await x.save(path);
const check=await wb.inspect({kind:"table",range:"Data Dictionary!A1:E35",include:"values",tableMaxRows:35,tableMaxCols:5}); console.log(check.ndjson);
