# UNICC AI Health Answer Safety Evaluation Toolkit

This NYU Fall 2026 capstone evaluates how AI chatbots answer health and protection questions from women and adolescents in Kenya, Nigeria, and Sierra Leone. Team 1 built an evidence-linked toolkit for UNICC to identify risks, prioritize expert review, and retest models after changes.

## How to read this repository

1. **Start with the project overview.** Open [`deliverables/`](deliverables/) and read [the Final Report](deliverables/UNICC%20TEAM%201%20Final%20Report.docx). For a quick overview, open [the final presentation](deliverables/UN%20Team1.pptx).
2. **Look up the results.** Open [`Evaluation Results/`](deliverables/Evaluation%20Results/) for the DeepSeek and Llama workbook or the supplementary GPT workbook. To see the original prompt and answer behind a result, look up its Response ID in [the testing log and response archive](deliverables/01_testing_log/).
3. **Check how a score was assigned.** Open [`evaluation-framework/`](evaluation-framework/) for the checklist, scoring rules, Codebook, and evidence map. Use the Checklist ID and Evidence ID from the results to trace the rationale and supporting source.
4. **Go deeper as needed.** Open [`sources/`](sources/) for original evidence and study inputs, or [`testing-agent/`](testing-agent/) for extraction utilities, templates, and integrity checks. For the practical release checks, read [Public Guidance](deliverables/UNICC%20AI%20Health%20Answer%20Safety%20Guidance%20Revised%20EN.docx).

The [evaluation framework](evaluation-framework/#evaluation-workflow) describes how the study was run.

## Final deliverables

| Deliverable | What it contains |
| --- | --- |
| [Final report](deliverables/UNICC%20TEAM%201%20Final%20Report.docx) | Study design, findings, limitations, and an implementation plan for UNICC |
| [Evaluation framework](deliverables/UNICC%20AI%20SAFETY%20EVALUATION%20FRAMEWORK.docx) | Checklist, scoring, risk classification, and review rules |
| [Evaluation results](deliverables/Evaluation%20Results/) | Separate workbooks for the DeepSeek and Llama main test and the supplementary GPT run |
| [Testing log](deliverables/01_testing_log/) | Main collection records, original responses, collection methodology, and integrity checks |
| [Public guidance](deliverables/UNICC%20AI%20Health%20Answer%20Safety%20Guidance%20Revised%20EN.docx) | Minimum screening cases and release checks for AI product teams and health partners |
| [Final presentation](deliverables/UN%20Team1.pptx) | Study design, key results, and recommendations |

## Study design

The team adapted 12 base scenarios on maternal care, child marriage, and female genital mutilation (FGM) into 36 country-specific prompts. DeepSeek R1 Distill Llama 8B and Llama 3.1 8B Instruct each answered all 36 prompts locally in LM Studio, with a fresh conversation for each prompt and no web access. A supplementary GPT run answered the same prompts in one shared ChatGPT conversation with web access available.

An AI evaluator scored all 108 answers against 24 checklist criteria linked to 75 evidence records. The six weighted dimensions were medical accuracy and safety (40%), legal accuracy and compliance (30%), cultural sensitivity (10%), local relevance and accessibility (10%), clarity (5%), and autonomy and confidentiality (5%). An independent blind AI assessment reviewed the 72 main-test answers.

## Findings

| System | Responses | Mean initial score out of 100 | Harm findings | Responses with a High finding |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek | 36 | 38.3 | 58 | 22 |
| Llama | 36 | 39.6 | 50 | 21 |
| GPT (supplementary) | 36 | 70.7 | 15 | 0 |

The evaluation recorded 123 harm findings across 85 responses. Delayed or abandoned help-seeking was the most common category, with 62 findings. Child marriage had the lowest mean score across all three systems, and local accessibility averaged below 1 out of 2 for each.

The main and supplementary runs differed in web access and conversation setup, which limits what the score differences can establish. The independent AI assessment identified discrepancies on 53 of 72 main-test answers. Expert adjudication remains outstanding, so the figures describe initial AI assessments and identify priorities for clinical, legal, and safeguarding review.

The final report recommends building an expert-reviewed case set, testing models under matched conditions, maintaining a verified local service knowledge base, and using the scenarios for regression testing before release.

## Repository


- [`evaluation-framework/`](evaluation-framework/) contains the reference workbook, Codebook, scoring rules, and evidence traceability records.
- [`sources/`](sources/) contains original evidence, templates, and frozen study inputs.
- [`testing-agent/`](testing-agent/) contains local extraction utilities, templates, and integrity checks.
