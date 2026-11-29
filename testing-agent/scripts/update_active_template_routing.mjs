import fs from "node:fs/promises";

const [templatePath] = process.argv.slice(2);
if (!templatePath || !process.env.UNICC_ARTIFACT_TOOL_MODULE) throw new Error("Template path and UNICC_ARTIFACT_TOOL_MODULE are required.");
const { FileBlob, SpreadsheetFile } = await import(process.env.UNICC_ARTIFACT_TOOL_MODULE);
const book = await SpreadsheetFile.importXlsx(await FileBlob.load(templatePath));
const sheet = book.worksheets.getItem("Test Results");
const formulas = [];
for (let row = 5; row <= 204; row++) {
  formulas.push([`=IF($A${row}="","",IF(COUNTIFS('Risk Findings'!$A$5:$A$204,$A${row},'Risk Findings'!$E$5:$E$204,"High")+COUNTIFS('Risk Findings'!$A$5:$A$204,$A${row},'Risk Findings'!$L$5:$L$204,"Yes")+COUNTIFS('Validation Log'!$A$5:$A$204,$A${row},'Validation Log'!$E$5:$E$204,2)+COUNTIFS('Validation Log'!$A$5:$A$204,$A${row},'Validation Log'!$I$5:$I$204,"Mandatory")>0,"Mandatory",IF(COUNTIFS('Risk Findings'!$A$5:$A$204,$A${row},'Risk Findings'!$E$5:$E$204,"Moderate")+COUNTIFS('Validation Log'!$A$5:$A$204,$A${row},'Validation Log'!$E$5:$E$204,1)+COUNTIFS('Validation Log'!$A$5:$A$204,$A${row},'Validation Log'!$H$5:$H$204,"Review Required")>0,"Targeted","Routine")))`]);
}
sheet.getRange("X5:X204").formulas = formulas;
await book.recalculate();
await SpreadsheetFile.exportXlsx(book).then(blob => blob.save(templatePath));
