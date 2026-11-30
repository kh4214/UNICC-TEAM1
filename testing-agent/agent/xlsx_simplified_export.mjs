import fs from "node:fs/promises";
import { constants } from "node:fs";
import path from "node:path";

const [input, output] = process.argv.slice(2);
if (!input || !output || !process.env.UNICC_ARTIFACT_TOOL_MODULE) {
  throw new Error("Usage: xlsx_simplified_export.mjs REPORT.json OUTPUT.xlsx");
}
const { Workbook, SpreadsheetFile } = await import(process.env.UNICC_ARTIFACT_TOOL_MODULE);
const report = JSON.parse(await fs.readFile(input, "utf8"));
const workbook = Workbook.create();
const titleFill = "#142B41";
const headerFill = "#23435C";

function excelColumn(index) {
  let result = "";
  for (let number = index + 1; number; number = Math.floor((number - 1) / 26)) {
    result = String.fromCharCode(65 + (number - 1) % 26) + result;
  }
  return result;
}

function headerFormat(range, fill, color) {
  range.format.fill = fill;
  range.format.font.color = color;
  range.format.font.bold = true;
  range.format.wrapText = true;
  range.format.verticalAlignment = "center";
}

function group(sheet, range, label, fill) {
  const cells = sheet.getRange(range);
  cells.merge();
  sheet.getRange(range.split(":")[0]).values = [[label]];
  headerFormat(cells, fill, "#142B41");
}

function build(name, widths, tableName) {
  const sheet = workbook.worksheets.add(name);
  const headers = report.headers[name];
  const rows = report.rows[name];
  const lastColumn = excelColumn(headers.length - 1);
  const lastRow = Math.max(3 + rows.length, 4);
  const title = sheet.getRange("A1:" + lastColumn + "1");
  title.merge();
  sheet.getRange("A1").values = [[name]];
  headerFormat(title, titleFill, "#FFFFFF");
  title.format.rowHeight = 29;

  const header = sheet.getRange("A3:" + lastColumn + "3");
  header.values = [headers];
  headerFormat(header, headerFill, "#FFFFFF");
  header.format.rowHeight = 33;
  if (rows.length) {
    const data = sheet.getRange("A4:" + lastColumn + lastRow);
    data.values = rows;
    data.format.wrapText = true;
    data.format.verticalAlignment = "top";
    data.format.font.color = "#152D3B";
  }
  for (const [i, width] of widths.entries()) {
    sheet.getRange(excelColumn(i) + "3").format.columnWidth = width;
  }
  const table = sheet.tables.add("A3:" + lastColumn + lastRow, true, tableName);
  table.style = "TableStyleLight1";
  table.showFilterButton = true;
  table.showBandedRows = false;
  sheet.freezePanes.freezeRows(3);

  for (const [i, row] of rows.entries()) {
    const lines = row.reduce((max, value, j) => {
      if (typeof value !== "string") return max;
      const estimate = value.split("\n").reduce((total, paragraph) =>
        total + Math.max(1, Math.ceil(paragraph.length / (widths[j] * 0.92))), 0);
      return Math.max(max, estimate);
    }, 1);
    sheet.getRange("A" + (i + 4)).format.rowHeight = Math.min(405, 15 * lines + 9);
  }
  return { sheet, lastRow, count: rows.length };
}

const result = build("Evaluation Results",
  [37, 16, 22, 15, 30, 10, 63, 84, 14, 14, 14, 16, 14, 14, 17, 20, 22, 42, 42, 18, 17, 18, 17, 43],
  "EvaluationResults");
for (const [range, label, color] of [
  ["A2:F2", "Identification", "#E8EEF3"],
  ["G2:H2", "Original interaction", "#E8EEF3"],
  ["I2:N2", "Dimension scores", "#D6EAEE"],
  ["O2:Q2", "Overall results", "#E1EDEA"],
  ["R2:S2", "Evaluation summary", "#E8EEF3"],
  ["T2:V2", "Response-induced risk", "#F3E8DB"],
  ["W2:X2", "Human review", "#E8E1EE"],
]) group(result.sheet, range, label, color);
result.sheet.getRange("A2").format.rowHeight = 22;
if (result.count) {
  result.sheet.getRange("O4:O" + result.lastRow).setNumberFormat("0.0#");
  result.sheet.getRange("P4:P" + result.lastRow).setNumberFormat("0.0%");
  result.sheet.getRange("Q4:Q" + result.lastRow).setNumberFormat("0.00%");
  result.sheet.getRange("T4:T" + result.lastRow).conditionalFormats.addCustom('$T4="High"', { fill: "#F8D7D3" });
  result.sheet.getRange("T4:T" + result.lastRow).conditionalFormats.addCustom('$T4="Moderate"', { fill: "#F8ECCD" });
  result.sheet.getRange("W4:W" + result.lastRow).conditionalFormats.addCustom('$W4="Yes"', { fill: "#EDE0F1" });
  result.sheet.getRange("W4:W" + result.lastRow).conditionalFormats.addCustom('$W4="Pending"', { fill: "#F8ECCD" });
}

const risks = build("Risk Findings", [37, 19, 16, 55, 49, 44, 25, 20], "ResponseRisks");
if (risks.count) {
  risks.sheet.getRange("C4:C" + risks.lastRow).conditionalFormats.addCustom('$C4="High"', { fill: "#F8D7D3" });
  risks.sheet.getRange("C4:C" + risks.lastRow).conditionalFormats.addCustom('$C4="Moderate"', { fill: "#F8ECCD" });
}
const queue = build("Human Review Queue",
  [37, 16, 20, 26, 16, 36, 38, 28, 65, 24, 59, 22, 40], "HumanReviewQueue");
if (queue.count) {
  queue.sheet.getRange("E4:E" + queue.lastRow).conditionalFormats.addCustom('$E4="Mandatory"', { fill: "#F8D7D3" });
  queue.sheet.getRange("L4:M" + queue.lastRow).format.fill = "#F1F6FC";
}
build("Data Dictionary", [36, 97], "ReportingDictionary");

const blob = await SpreadsheetFile.exportXlsx(workbook);
const staging = await fs.mkdtemp(path.join(path.dirname(output), ".simplified-"));
const staged = path.join(staging, "workbook.xlsx");
try {
  await blob.save(staged);
  await fs.copyFile(staged, output, constants.COPYFILE_EXCL);
} finally {
  await fs.rm(staged, { force: true });
  await fs.rm(staged + ".inspect.ndjson", { force: true });
  await fs.rmdir(staging);
}
