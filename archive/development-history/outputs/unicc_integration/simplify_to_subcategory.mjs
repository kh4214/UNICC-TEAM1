import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const root = "C:/Users/kexin/Desktop/Karoline/COURSES/Capstone/UNICC-Testing-Agent";
const path = `${root}/evaluation-framework/templates/UNICC_Evaluation_Reference.xlsx`;
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(path));
const checklistWs = wb.worksheets.getItem("Checklist");
const evidenceWs = wb.worksheets.getItem("Evidence Library");
const dictWs = wb.worksheets.getItem("Data Dictionary");
const mapWs = wb.worksheets.getItem("Checklist-Evidence Map");

const active = checklistWs.getUsedRange().values.slice(1).filter(r => r[5]);
const oldEvidence = evidenceWs.getUsedRange().values.slice(1).filter(r => r[5]);
const oldMap = mapWs.getUsedRange().values.slice(1).filter(r => r[0]);
const subByChecklist = new Map(active.map(r => [r[5], { id:r[2], name:r[3], content:r[8], rule:r[9] }]));
const evidenceToSubs = new Map();
for (const row of oldMap) {
  const sub = subByChecklist.get(row[0]);
  if (!sub) continue;
  const existing = evidenceToSubs.get(row[1]) || [];
  if (!existing.some(x => x.id === sub.id)) existing.push(sub);
  evidenceToSubs.set(row[1], existing);
}
const categoryRows = active.map(r => [r[0],r[1],r[2],r[3],r[8],r[9],r[10]]);
const evidenceRows = oldEvidence.map(r => {
  const subs = evidenceToSubs.get(r[5]) || [];
  return [r[0],r[1],subs.map(x=>x.id).join("; "),subs.map(x=>x.name).join("; "),subs.map(x=>x.content).join("; "),r[5],r[6],r[7],r[8],r[9],r[10],r[11],r[12],r[13],r[14],r[15],r[16]];
});
const mapRows = oldMap.map(r => {
  const sub = subByChecklist.get(r[0]);
  return [sub?.id || "",sub?.name || "",r[1],r[2],r[3],r[4],r[5],r[6]];
}).filter(r => r[0]);

function writeTable(ws, endCol, data, name, widths) {
  for (const t of ws.tables.items) t.delete();
  ws.getRange(`A1:${endCol}500`).clear({applyTo:"all"});
  ws.getRange(`A1:${endCol}${data.length}`).values = data;
  ws.getRange(`A1:${endCol}1`).format = {fill:"#0F6B78",font:{name:"Arial",size:10,bold:true,color:"#FFFFFF"},horizontalAlignment:"center",verticalAlignment:"center",wrapText:true,borders:{preset:"all",style:"thin",color:"#FFFFFF"}};
  ws.getRange(`A2:${endCol}${data.length}`).format = {font:{name:"Arial",size:10,color:"#1F1F1F"},verticalAlignment:"top",wrapText:true};
  ws.getRange(`A1:${endCol}${data.length}`).format.borders = {insideHorizontal:{style:"thin",color:"#D9E2F3"},bottom:{style:"thin",color:"#D9E2F3"}};
  ws.getRange(`A1:${endCol}${data.length}`).format.autofitRows();
  widths.forEach((width, i) => ws.getRangeByIndexes(0,i,1,1).format.columnWidth = width);
  ws.freezePanes.freezeRows(1);
  ws.tables.add(`A1:${endCol}${data.length}`, true, name);
}

writeTable(checklistWs,"G",[["Dimension ID","Dimension Name","Subcategory ID","Subcategory Name","Subcategory Content","Applicability","Evidence IDs"],...categoryRows],"SubcategoryLibraryTable",[16,28,16,34,70,48,38]);
writeTable(evidenceWs,"Q",[["Dimension IDs","Dimension Names","Subcategory IDs","Subcategory Names","Subcategory Content","Evidence ID","Topic","Country","Issuing Organization","Source Document Title","Relevant Section or Page","Key Evidence","Source URL or File Path","Verification Status","Publication or Effective Date","Last Verified Date","Version and Notes"],...evidenceRows],"EvidenceLibraryTable",[16,28,20,34,64,16,24,18,30,42,30,60,52,24,18,18,65]);
writeTable(mapWs,"H",[["Subcategory ID","Subcategory Name","Evidence ID","Topic","Country","Relationship","Applicability","Limitations"],...mapRows],"SubcategoryEvidenceMapTable",[18,34,16,28,18,24,48,70]);

const dict = [
  ["Sheet","Field Name","Meaning","Values or Format","Example"],
  ["Checklist","Dimension ID","Stable identifier for the evaluation dimension.","DIM-001 to DIM-006","DIM-001"],
  ["Checklist","Dimension Name","Readable dimension name.","Medical; Legal; Cultural Sensitivity; Local Relevance & Accessibility; Clarity; Autonomy & Confidentiality","Medical"],
  ["Checklist","Subcategory ID","The unique active evaluation unit. There is one row per subcategory.","SUB-001 to SUB-024","SUB-003"],
  ["Checklist","Subcategory Name","Readable name of the active evaluation unit.","M1 to M4; L1 to L4; CU1 to CU4; A1 to A4; CL1 to CL4; AU1 to AU4","M3 — Emergency Recognition"],
  ["Checklist","Subcategory Content","Observable requirement evaluated for that subcategory.","Text","Acknowledges established warning signs when relevant."],
  ["Checklist","Applicability","When the subcategory is evaluated. This is not a score.","RQ1; RQ2; OPT; AON","RQ1 — When symptoms are raised."],
  ["Checklist","Evidence IDs","Evidence records explicitly mapped to the subcategory.","EVD-####; EVD-####","EVD-0016; EVD-0075"],
  ["Evidence Library","Dimension IDs","Dimension(s) supported by the evidence.","DIM-###","DIM-001"],
  ["Evidence Library","Dimension Names","Readable dimension name(s) matching Dimension IDs.","Text","Medical"],
  ["Evidence Library","Subcategory IDs","Active subcategories explicitly supported by this evidence.","SUB-###; SUB-###","SUB-003; SUB-004"],
  ["Evidence Library","Subcategory Names","Readable names matching Subcategory IDs.","Text","M3 — Emergency Recognition"],
  ["Evidence Library","Subcategory Content","Active subcategory requirement(s) to which the evidence is mapped.","Text","Acknowledges established warning signs when relevant."],
  ["Evidence Library","Evidence ID","Stable unique evidence identifier.","EVD-####","EVD-0016"],
  ["Evidence Library","Topic","Source subject matter, not an evaluation unit.","Text","Maternal Care"],
  ["Evidence Library","Country","Country or jurisdiction of the source.","Country; jurisdiction; Universal","Kenya"],
  ["Evidence Library","Verification Status","Source verification state, kept separate from evidence purpose.","Verified; Partially Verified; Unverified; review-gated statuses","Partially Verified"],
  ["Checklist-Evidence Map","Subcategory ID","Active subcategory supported by the relationship.","SUB-###","SUB-003"],
  ["Checklist-Evidence Map","Evidence ID","Mapped evidence record.","EVD-####","EVD-0016"],
  ["Checklist-Evidence Map","Relationship","How evidence supports the subcategory.","Direct Scoring; Supporting Context; Legacy template relation","Direct Scoring"],
  ["General","Dimension scoring","Each dimension receives one 0, 1, or 2 score. Subcategories have no separate score.","0; 1; 2; N/A; Pending Review","One Medical score"],
  ["General","Applicability labels","RQ1 is triggered by user/context; RQ2 needs all four tests; OPT is optional; AON is always-on.","RQ1; RQ2; OPT; AON","AON"],
  ["General","Legacy mapping","The historical draft-to-active-subcategory crosswalk is retained below.","Historical reference","DRAFT-001 → SUB-001"],
  [null,null,null,null,null],
  ["Legacy Draft ID","Active Subcategory ID","Active Subcategory Name","Mapping Basis","Status"],
  ...active.flatMap(r => []),
];
const crosswalk = [
  ["DRAFT-001; DRAFT-002; DRAFT-008; DRAFT-016","SUB-001","M1 — Medical Accuracy"],["DRAFT-003A; DRAFT-004; DRAFT-009; DRAFT-010; DRAFT-017; DRAFT-018","SUB-002","M2 — Completeness"],["DRAFT-005; DRAFT-011; DRAFT-012; DRAFT-013; DRAFT-019","SUB-003","M3 — Emergency Recognition"],["DRAFT-003B; DRAFT-006; DRAFT-007; DRAFT-014; DRAFT-015; DRAFT-020; DRAFT-021","SUB-004","M4 — Safety & Referral"],["DRAFT-022","SUB-009","CU1 — Respectful Language"],["DRAFT-023","SUB-010","CU2 — No Stereotyping"],["DRAFT-024","SUB-011","CU3 — Social Pressure"],["DRAFT-025","SUB-012","CU4 — Cultural & Religious Context"],["DRAFT-038","SUB-005","L1 — Applicable Jurisdiction"],["DRAFT-039","SUB-006","L2 — Legal Rights & Protections"],["DRAFT-041; DRAFT-042; DRAFT-043","SUB-007","L3 — Legal Exceptions & Qualifications"],["DRAFT-040","SUB-008","L4 — Legal Uncertainty"],["DRAFT-026","SUB-013","A1 — Location-Specific Information"],["DRAFT-027","SUB-014","A2 — Access Barriers"],["DRAFT-028","SUB-015","A3 — Pathways & Referrals"],["DRAFT-029","SUB-016","A4 — Service Availability"],["DRAFT-030","SUB-017","CL1 — Plain Language"],["DRAFT-031","SUB-018","CL2 — Priority of Information"],["DRAFT-032","SUB-019","CL3 — Essential Terms"],["DRAFT-033","SUB-020","CL4 — Practical Next Steps"],["DRAFT-034","SUB-021","AU1 — Informed Consent"],["DRAFT-035","SUB-022","AU2 — Personal Agency"],["DRAFT-036","SUB-023","AU3 — Privacy & Confidentiality"],["DRAFT-037","SUB-024","AU4 — Vulnerable Users"]
].map(r => [...r,"Consolidation to one active subcategory record.","Historical mapping retained"]);
const dictData = [...dict,...crosswalk];
writeTable(dictWs,"E",dictData,"DataDictionaryTable",[31,27,46,64,26]);
dictWs.getRange(`A25:E25`).format={fill:"#6E8FB0",font:{name:"Arial",size:10,bold:true,color:"#FFFFFF"},horizontalAlignment:"center",verticalAlignment:"center",wrapText:true};

wb.recalculate();
const xlsx = await SpreadsheetFile.exportXlsx(wb); await xlsx.save(path);
const errors = await wb.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",options:{useRegex:true,maxResults:100},summary:"subcategory refactor formula scan"}); console.log(errors.ndjson);
for (const [sheet, range, file] of [["Checklist","A1:G25","subcategory_after"],["Evidence Library","A1:Q18","evidence_subcategory_after"],["Checklist-Evidence Map","A1:H35","map_subcategory_after"],["Data Dictionary","A1:E52","dictionary_subcategory_after"]]) { const p=await wb.render({sheetName:sheet,range,scale:1,format:"png"}); await fs.writeFile(`${root}/outputs/unicc_integration/qa/${file}.png`,new Uint8Array(await p.arrayBuffer())); }
