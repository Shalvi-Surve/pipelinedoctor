# PipelineDoctor — Data Pilot Starter

This starter creates controlled, intentionally failing GitHub Actions runs for the first Superbuilt feedback checkpoint.

## Important
These are **controlled pilot runs**, not GHALogs records and not naturally occurring production failures. State this clearly in the checkpoint report.

## 1. Create a GitHub repository
Create a new repository named `pipelinedoctor-data-pilot` (public is easiest for review; do not put secrets or private code in it). Upload/push this folder to its default branch.

## 2. Trigger the workflows
Each workflow runs on `workflow_dispatch` and on pushes to the default branch. In GitHub:
1. Open the repository → **Actions**.
2. Select each workflow on the left.
3. Click **Run workflow**.
4. Wait for it to finish and confirm it is marked **Failure**.

The three workflows intentionally fail:
- `01-dependency-resolution.yml`
- `02-test-assertion.yml`
- `03-build-compilation.yml`

## 3. Download actual logs
For each failed run:
1. Actions → click the failed run.
2. Open the failed job.
3. Use the log toolbar menu → **Download log archive**.
4. Save each ZIP under `data/raw/` (create this folder locally).
5. Record the repository, run ID, job name, step name, conclusion, log ZIP filename and date in `data/run_manifest.csv`.

Do not commit raw logs to GitHub.

## 4. Parse and redact
Install Python 3.10+ if needed, then:
```bash
python scripts/parse_logs.py --input data/raw --output data/processed
```
The script scans text-like files in the downloaded log archives, redacts common token/secret patterns, and writes a CSV inventory with evidence excerpts and source line numbers. It does not infer a failure category automatically.

## 5. Label guide
Use `docs/label_guide.md` to label each usable failed step manually. If the log is absent, truncated before the failure, or ambiguous, use `INSUFFICIENT_EVIDENCE` rather than forcing a category.

## 6. What to report
Report the actual number of runs triggered, logs downloaded, files parsed, usable/missing/truncated cases, and manually reviewed labels. Do not claim 20–30 cases if you only ran three workflows.
