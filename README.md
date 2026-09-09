# Jinkun Huang — Engineering & AI Evaluation Portfolio

Four independent, inspectable projects: executable code review, Chinese search relevance, Mandarin language QA, and a React / Next.js portfolio interface.

**Publication context:** These project editions were made with AI assistance in **September 2026**. Synthetic samples, authored labels and teaching examples are explicitly documented in each project. This repository existed as an empty container before these files were added; its earlier creation date does not establish earlier creation of these projects.

## Explore the projects

| Project | What you can inspect | Evidence |
|---|---|---|
| [Code Evaluation Benchmark](ai-code-evaluation-benchmark/) | Requirements, paired constructed Python candidates, failure reasons and exact case outcomes | 20 tasks · 40 candidates · 240 executed checks |
| [Chinese Search Relevance](chinese-search-relevance-evaluation/) | Query intent, graded relevance, deterministic baseline and per-query diagnostics | 40 queries · 120 candidate snippets · macro nDCG@3 0.7999 on this fixture |
| [Mandarin Annotation & Localization QA](mandarin-annotation-localization-qa/) | Context, intent labels, terminology, proposed corrections and mechanical rules | 48 examples · 32 deliberately flawed records · 8 intents |
| [AI Evaluation Portfolio Web](ai-evaluation-portfolio-web/) | React / Next.js / TypeScript source, skill filters and interactive review exercise | Static build · six linked projects · tested filter/decision logic |

## Quick review

Start with a project's README, inspect the source data and method, then open its generated results. Every project includes commands to rerun its checks from that project directory. The Python evaluation paths use the standard library; optional PNG generation requires Pillow. The web project uses Node.js and npm.

![Code evaluation overview](ai-code-evaluation-benchmark/results/overview.svg)

## Evidence boundaries

- The code candidates are constructed fixtures, not sampled outputs from actual AI models. Execute only trusted code; the subprocess runner is not a security sandbox.
- Search labels and language annotations are authored examples, not independently collected human gold judgments.
- Results measure the documented fixture and workflow. They do not establish production performance, historical employment, platform affiliation or past client delivery.
- New source and publication dates are preserved. No historical commits or platform relationships are fabricated.

## Earlier public projects

- [Bilingual LLM evaluation](https://github.com/mcgrannbiggieri-star/bilingual-llm-evaluation)
- [COCO annotation quality audit](https://github.com/mcgrannbiggieri-star/coco-annotation-quality-audit)
- [Regression model benchmark](https://github.com/mcgrannbiggieri-star/regression-model-benchmark)

For Turing or another application, each project directory has its own stable GitHub URL. Describe these as independent portfolio work and use the actual project period; a skills match does not make a portfolio a client's deliverable.
