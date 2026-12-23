# PipelineDoctor - CI/CD Failure Evidence Pilot

PipelineDoctor is an AI/ML-assisted CI/CD failure diagnosis project. This initial pilot focuses on collecting failed GitHub Actions logs, extracting diagnostic evidence, redacting common sensitive patterns, and preparing consistently labelled examples for later model development.

## Current Pilot Status

The current dataset contains three controlled GitHub Actions failures from this repository:

| Failure family | Controlled example |
|---|---|
| `DEPENDENCY_RESOLUTION` | Intentionally unavailable Python package |
| `TEST_ASSERTION` | Deliberately failing test assertion |
| `BUILD_COMPILATION` | Python syntax error |

These are controlled examples created for the project. They are not GHALogs records or naturally occurring production failures.

A separate synthetic fixture tests the `INSUFFICIENT_EVIDENCE` outcome. It is not counted as a fourth GitHub Actions run or failure-family example.

## Repository Structure

```text
PipelineDoctor/
├── .github/workflows/
├── data/
│   ├── raw/                 # Local-only downloaded log archives
│   ├── processed/           # Generated evidence inventory
│   └── test_fixtures/
│       └── insufficient_evidence.txt
├── docs/
│   ├── evidence/
│   │   ├── clear_evidence_example.md
│   │   └── insufficient_evidence_example.md
│   ├── label_guide.md
│   ├── pilot_summary.md
│   ├── run_manifest.csv
│   ├── run_manifest_template.csv
│   └── sample_inventory.md
└── scripts/
    ├── parse_logs.py
    ├── check_insufficient_evidence.py
    └── test_redaction.py
```

## 1. Controlled GitHub Actions Runs

The repository contains three intentionally failing workflows. Each can be triggered using `workflow_dispatch` or the configured push event.

Repository: https://github.com/Shalvi-Surve/pipelinedoctor

Open the repository's Actions tab, select a workflow, trigger it, and confirm that the run finishes with a failure.

## 2. Run Manifest and Data Collection

The run manifest is maintained at `docs/run_manifest.csv`.

It records repository, run ID, job ID, workflow, job and step names, conclusion, log archive, log member, log status, manually assigned label, decisive line numbers, and notes.

Downloaded log archives are stored locally under `data/raw/`. Do not commit raw logs to GitHub.

## 3. Evidence Extraction and Redaction

Run the parser from the project root:

```bash
python scripts/parse_logs.py --input data/raw --output data/processed
```

The parser:
- Reads downloaded log archives.
- Extracts selected diagnostic evidence and nearby context.
- Retains source line references.
- Redacts common token, secret, and email patterns.
- Generates `data/processed/evidence_inventory.csv`.

The parser extracts evidence; it does not currently predict failure categories or perform ML classification.

## 4. Failure Labelling

Use `docs/label_guide.md` to assign the three pilot failure-family labels consistently.

`INSUFFICIENT_EVIDENCE` is an abstention outcome, not a fourth failure family. Use it when available evidence is insufficient to support a reliable category.

Test the synthetic no-signal fixture with:

```bash
python scripts/check_insufficient_evidence.py --input data/test_fixtures/insufficient_evidence.txt
```

## 5. Validation

Run the synthetic redaction checks:

```bash
python scripts/test_redaction.py
```

The current test suite checks representative bearer-token, API-key, email, and diagnostic-text examples. Passing these tests does not guarantee detection of every possible secret format.

## 6. Documentation

- `docs/run_manifest.csv` — metadata for the three controlled runs.
- `docs/sample_inventory.md` — pilot dataset and data-quality inventory.
- `docs/label_guide.md` — failure-family definitions and labelling criteria.
- `docs/evidence/clear_evidence_example.md` — example with identifiable diagnostic evidence.
- `docs/evidence/insufficient_evidence_example.md` — synthetic insufficient-evidence test.
- `docs/pilot_summary.md` — summary of the initial pilot and its findings.

## 7. Current Limitations and Next Steps

This is an initial feasibility pilot, not a production-ready diagnosis system.

Current limitations:
- Only three controlled GitHub Actions failure examples are included.
- All three examples originate from one repository.
- The insufficient-evidence case is a separate synthetic fixture.
- Failure labels are manually assigned.
- The parser uses selected diagnostic patterns and does not yet classify failures.
- Redaction validation covers representative synthetic cases, not every possible sensitive-data format.
- No ML model has been trained or evaluated yet.

The next development stage is to expand and review the dataset, establish reproducible data splits, implement baseline failure-family classification, evaluate its performance, and build a local demonstration interface.

PipelineDoctor is intended to provide diagnostic leads and supporting evidence for human review, not definitive root-cause attribution or autonomous code repair.