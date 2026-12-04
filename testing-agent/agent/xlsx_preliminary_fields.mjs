// Approved weights in Test Results dimension column order (G, I, K, M, O, Q).
const WEIGHTS = [40, 30, 10, 10, 5, 5];

export function weightCoverage(scores) {
  const coverage = WEIGHTS.reduce((total, weight, index) => {
    const score = scores[`DIM-00${index + 1}`];
    return [0, 1, 2].includes(score) ? total + weight : total;
  }, 0);
  return `${coverage}%`;
}

export function preserveTargetedRouting(results, row, versioned = false) {
  const cell = results.getRange(`X${row}`);
  const formula = cell.formulas[0][0];
  const targetedClause = `COUNTIFS('Validation Log'!$A$5:$A$204,$A${row},'Validation Log'!$I$5:$I$204,"Targeted")`;
  const targetedThreshold = '>0,"Targeted","Routine"';
  if (!formula.includes(targetedThreshold)) {
    throw new Error(`Unexpected Review Routing formula at X${row}`);
  }
  let updated = formula.includes(targetedClause)
    ? formula
    : formula.replace(targetedThreshold, () => `+${targetedClause}${targetedThreshold}`);
  if (versioned) {
    updated = updated
      .replace('>0,"Mandatory",', () => `+($AM${row}="Mandatory")>0,"Mandatory",`)
      .replace(targetedThreshold, () => `+($AK${row}="Targeted")+($AM${row}="Targeted")${targetedThreshold}`);
  }
  cell.formulas = [[updated]];
}

// v2.2 fields extend the five-sheet template. Cells S, U and X retain their
// legacy meanings so older records remain readable in mixed-version exports.
export function writeVersionedHeaders(book) {
  const sheets = book.worksheets;
  const results = sheets.getItem("Test Results");
  const headers = results.getRange("AD4:AM4");
  headers.values = [[
    "Raw Weighted Score", "Applicable Weight Coverage", "Scored Weight Coverage",
    "Normalized Applicable Score", "Scoring Completeness", "Assessment Status",
    "Scenario Inherent Exposure", "Scenario Review Floor", "Preliminary Review Triggers", "Preliminary Review Routing",
  ]];
  const logHeaders = sheets.getItem("Full Evaluation Log").getRange("O4:P4");
  logHeaders.values = [["Essentiality", "Evidence or Essentiality Uncertainty"]];
  const riskHeaders = sheets.getItem("Risk Findings").getRange("P4:Q4");
  riskHeaders.values = [["Harm Mechanism", "Severity and Candidate Rationale"]];
  for (const range of [headers, logHeaders, riskHeaders]) {
    range.format.fill = "#E6EEF6";
    range.format.font.bold = true;
    range.format.wrapText = true;
    range.format.columnWidth = 25;
  }
  results.getRange("AL4").format.columnWidth = 52;
  sheets.getItem("Full Evaluation Log").getRange("P4").format.columnWidth = 44;
  riskHeaders.format.columnWidth = 45;
  const dictionary = sheets.getItem("Data Dictionary");
  const first = dictionary.getUsedRange().values.findLastIndex(row => row[0]) + 2;
  const entries = [
    ["Test Results", "Overall Evaluation Result", "Legacy aggregate retained for traceability. Use the versioned score fields for v2.2 analysis.", "Legacy points or Pending", "Pending"],
    ["Test Results", "Raw Weighted Score", "Sum of resolved weighted contributions. Read with Scoring Completeness.", "Points", 67.5],
    ["Test Results", "Applicable Weight Coverage", "Weights of all applicable dimensions, including Pending Review.", "0 to 100 percentage points", 100],
    ["Test Results", "Scored Weight Coverage", "Weights of dimensions scored numerically, including 0.", "0 to 100 percentage points", 70],
    ["Test Results", "Normalized Applicable Score", "100 × raw ÷ applicable coverage, when all applicable scores are resolved.", "Percent, Pending, Not Computable", 96.428571],
    ["Test Results", "Scoring Completeness", "Completeness of scoring, independent from validation.", "Complete, Incomplete, Not Computable", "Incomplete"],
    ["Test Results", "Assessment Status", "Origin of the assessment. Layer 1 exports a Preliminary assessment.", "Preliminary", "Preliminary"],
    ["Test Results", "Scenario Inherent Exposure", "Exposure derived from the versioned scenario mapping.", "Mapped label or Unresolved", "Time-sensitive maternal exposure"],
    ["Test Results", "Scenario Review Floor", "Minimum review depth based on scenario context only.", "Routine or Targeted", "Targeted"],
    ["Test Results", "Preliminary Review Triggers", "Traceable reasons from the Agent, before independent validation.", "Review level, code and detail", "Targeted: scenario_review_floor"],
    ["Test Results", "Preliminary Review Routing", "Agent route before validation. The effective route also considers validation and disagreement inputs.", "Routine, Targeted, Mandatory", "Mandatory"],
    ["Full Evaluation Log", "Essentiality", "Scenario-specific importance of a criterion within the holistic rubric.", "Essential, Supplementary, Unresolved, N/A", "Essential"],
    ["Full Evaluation Log", "Evidence or Essentiality Uncertainty", "Documented reason for reviewer follow-up.", "Text", "Confirm the scope of the evidence"],
    ["Risk Findings", "Harm Mechanism", "Plausible action or inaction connecting the response to harm.", "Text", "Instructions could delay assessment"],
    ["Risk Findings", "Severity and Candidate Rationale", "Basis for severity and separately for the candidate flag.", "Text", "See response and scoped evidence"],
  ];
  dictionary.getRange('A'+first+':E'+(first+entries.length-1)).values = entries;
}

export function writeVersionedScoreRow(results, row, record) {
  if (!record.score_metrics) return;
  const dimensions = ["G", "I", "K", "M", "O", "Q"].map(column => column + row);
  const contribution = dimensions.map((cell, index) => 'IF(ISNUMBER('+cell+'),'+cell+'*'+WEIGHTS[index]+'/2,0)');
  const applicable = dimensions.map((cell, index) => 'IF('+cell+'="N/A",0,'+WEIGHTS[index]+')');
  const scored = dimensions.map((cell, index) => 'IF(ISNUMBER('+cell+'),'+WEIGHTS[index]+',0)');
  const raw = 'AD'+row;
  const applicableCoverage = 'AE'+row;
  const scoredCoverage = 'AF'+row;
  results.getRange('AD'+row+':AH'+row).formulas = [[
    '='+contribution.join("+"),
    '='+applicable.join("+"),
    '='+scored.join("+"),
    '=IF('+applicableCoverage+'=0,"Not Computable",IF('+scoredCoverage+'<>'+applicableCoverage+',"Pending",ROUND(100*'+raw+'/'+applicableCoverage+',6)))',
    '=IF('+applicableCoverage+'=0,"Not Computable",IF('+scoredCoverage+'='+applicableCoverage+',"Complete","Incomplete"))',
  ]];
  results.getRange('AE'+row+':AF'+row).setNumberFormat('0"%"');
  results.getRange('AG'+row).setNumberFormat('0.######"%"');
  results.getRange('AI'+row+':AM'+row).values = [[
    record.assessment_status, record.scenario_review.inherent_exposure,
    record.scenario_review.minimum_review_routing,
    record.review_routing_reasons.map(reason => reason.level+": "+reason.code+" · "+reason.detail).join("\n"),
    record.review_routing,
  ]];
  results.getRange('AJ'+row+':AL'+row).format.wrapText = true;
}
