# PipelineDoctor - Pilot Sample Inventory

## 1. Dataset Overview

The initial PipelineDoctor pilot dataset consists of three deliberately generated GitHub Actions workflow failures from the public repository `Shalvi-Surve/pipelinedoctor`.

The samples were created to establish a controlled, reproducible starting point for testing workflow-run metadata matching, log retrieval, diagnostic evidence extraction and failure-family labelling.

| Attribute | Value |
|---|---|
| Source repository | `Shalvi-Surve/pipelinedoctor` |
| Number of workflow runs | 3 |
| Number of matched log records | 3 |
| Number of ZIP archives | 3 |
| Number of extracted evidence groups | 3 |
| Number of failure families represented | 3 |
| Log status of collected records | 3 USABLE |
| Collection type | Controlled GitHub Actions experiments |

## 2. Sample Distribution

| Sr. No. | Run ID | Job ID | Failure Family | Log Archive | Evidence Line |
|---|---|---|---|---|---|
| 1 | `51102131868` | `157799805002` | BUILD_COMPILATION | `build-compilation.zip` | 118 |
| 2 | `51102132231` | `157799805936` | DEPENDENCY_RESOLUTION | `dependency-resolution.zip` | 133 |
| 3 | `51102132276` | `157799806273` | TEST_ASSERTION | `test-assertion.zip` | 115 |

Each sample has a corresponding failed-step log member and matched workflow/job metadata in `docs/run_manifest.csv`.

## 3. Data Collection and Processing

The samples were generated through three intentionally failing GitHub Actions workflows:

1. Build compilation: a deliberately invalid Python function definition produced a syntax error.
2. Dependency resolution: an intentionally unavailable package and version produced package installation errors.
3. Test assertion: a deliberately failing assertion produced an assertion error.

The workflow logs were downloaded as ZIP archives and stored under `data/raw/`.

The parser in `scripts/parse_logs.py` processes the archives, excludes system metadata files, identifies diagnostic signals, groups nearby evidence lines and applies redaction before writing the processed inventory to `data/processed/evidence_inventory.csv`.

## 4. Data Quality Summary

| Data Quality Attribute | Observed Count | Notes |
|---|---:|---|
| Matched workflow runs | 3 | Run and job IDs recorded |
| Usable diagnostic logs | 3 | One per controlled workflow |
| Missing logs recorded | 0 | No missing log in this pilot |
| Truncated logs recorded | 0 | Not independently tested in this sample |
| Unsupported records recorded | 0 | No unsupported input recorded |
| Extracted evidence groups | 3 | One per collected archive |
| System metadata files | 3 | Excluded from diagnostic evidence extraction |

The three collected diagnostic records were marked USABLE in the run manifest. The absence of missing, truncated or unsupported records in this small pilot should not be interpreted as proof that these conditions are handled comprehensively.

## 5. Separate Insufficient-Evidence Test Fixture

A separate synthetic fixture is maintained at:

`data/test_fixtures/insufficient_evidence.txt`

It contains six general workflow progress messages without a recognizable diagnostic error. The current rule-based test script returns `INSUFFICIENT_EVIDENCE` and `UNDETERMINED`.

This fixture is a local test case, not a fourth GitHub Actions run, and is excluded from the collected sample count above.

## 6. Dataset Limitations

- The pilot contains only three samples.
- All samples originate from one repository.
- All three failures were deliberately generated in controlled workflows.
- The dataset does not represent naturally occurring production CI/CD failures.
- Each failure family currently has only one example.
- The current labels are manually assigned based on the controlled failure design and observed diagnostic evidence.
- The dataset is not sufficient to train or evaluate a generalisable ML classifier.
- Missing, truncated and conflicting log scenarios require additional validation.

## 7. Next Data Collection Steps

1. Expand the pilot with additional repositories and workflow configurations.
2. Collect multiple examples for each supported failure family.
3. Record missing, truncated and unsupported log cases separately.
4. Manually review diagnostic evidence and labels.
5. Preserve run, job and step identifiers for traceability.
6. Evaluate whether GHALogs or other appropriately licensed datasets can supplement the controlled pilot.

The current inventory is an initial feasibility dataset for validating the PipelineDoctor ingestion and evidence-extraction pipeline, not a benchmark for model performance.