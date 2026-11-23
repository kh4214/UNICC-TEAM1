import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
const path = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const dimIds = {D1:"DIM-001",D2:"DIM-002",D3:"DIM-003",D4:"DIM-004",D5:"DIM-005",D6:"DIM-006"};
const dimNames = {"DIM-001":"Medical","DIM-002":"Legal Accuracy & Compliance","DIM-003":"Cultural Sensitivity","DIM-004":"Local Relevance & Accessibility","DIM-005":"Clarity","DIM-006":"Autonomy & Confidentiality"};
const ev = wb.worksheets.getItem("Evidence Library");
const evRange = ev.getUsedRange(); const evValues = evRange.values;
for (let i=1;i<evValues.length;i++) { const row=evValues[i]; const ids=String(row[0]||"").split(";").map(x=>dimIds[x.trim()]||x.trim()).filter(Boolean); row[0]=ids.join("; "); row[1]=[...new Set(ids.map(x=>dimNames[x]||""))].filter(Boolean).join("; "); }
evRange.values = evValues;
const map = wb.worksheets.getItem("Checklist-Evidence Map");
const mapRange=map.getUsedRange(); const mapValues=mapRange.values;
const applicability = {R1:"RQ1",R2:"RQ2",O:"OPT",Conditional:"See Subcategory applicability"};
for (let i=1;i<mapValues.length;i++) mapValues[i][6] = applicability[String(mapValues[i][6]||"")] || mapValues[i][6];
mapRange.values=mapValues;
wb.recalculate(); const out=await SpreadsheetFile.exportXlsx(wb); await out.save(path);
const c=wb.worksheets.getItem("Checklist").getUsedRange().values.slice(1).filter(r=>r[2]); const e=ev.getUsedRange().values.slice(1).filter(r=>r[5]); const m=map.getUsedRange().values.slice(1).filter(r=>r[0]); console.log(JSON.stringify({subcategoryRows:c.length,evidenceRows:e.length,mapRows:m.length,legacyDimensionIds:e.filter(r=>/^D[1-6]$/.test(String(r[0]))).length,legacyApplicability:m.filter(r=>/^(R1|R2|O)$/.test(String(r[6]))).length}));
