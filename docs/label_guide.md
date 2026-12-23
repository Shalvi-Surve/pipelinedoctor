# Observable Failure-Family Label Guide

## 1. Purpose and Scope

This document defines the initial observable failure-family taxonomy used by PipelineDoctor.

The taxonomy is designed for consistent annotation of failed CI/CD workflow logs during the controlled-data pilot.

**Important:** Labels describe observable failure signatures in the available logs. They do not establish independently verified root causes.

The initial pilot uses three failure families and one separate insufficient-evidence outcome.

## 2. Failure-Family Definitions

| Label | Inclusion criteria | Exclusion criteria / Caution |
|---|---|---|
| `DEPENDENCY_RESOLUTION` | A package manager or installer explicitly cannot find, resolve, or satisfy a requested package/version, or reports a dependency conflict. | Do not assign merely because a generic setup or installation step failed. |
| `TEST_ASSERTION` | A test executes and reports an assertion mismatch or failed expectation, such as an expected-versus-actual value difference. | Do not assign to test discovery, environment setup, or compilation errors that prevent tests from executing. |
| `BUILD_COMPILATION` | A compiler, interpreter syntax check, bundler, or build tool reports a source-code or build compilation error. | Do not assign to dependency download failures unless compilation itself is the decisive failure. |

## 3. Insufficient-Evidence Handling

`INSUFFICIENT_EVIDENCE` is an abstention outcome, not a failure-family category.

It must be returned when the available evidence does not support a reliable assignment to one of the three failure families.

### Conditions for abstention

- The failed-step log is missing or empty.
- The log is truncated before the relevant diagnostic information.
- The available log does not contain a recognisable diagnostic signal.
- The log cannot be reliably matched to the corresponding failed run, job, or step.
- Multiple conflicting diagnostic signals prevent a defensible classification.

### Expected output convention

- Status: `INSUFFICIENT_EVIDENCE`
- Failure family: `UNDETERMINED`
- Explanation: State why the available evidence is insufficient.
- Suggested next step: Identify what additional log information or verification is needed.

**Rule:** Never force a failure-family prediction based solely on the workflow conclusion, job name, or step name.

## 4. Observable Diagnostic Examples

| Failure family | Example diagnostic signal | Initial investigative direction |
|---|---|---|
| `DEPENDENCY_RESOLUTION` | `No matching distribution found` | Check package name, requested version, and package registry availability. |
| `TEST_ASSERTION` | `AssertionError: Expected 10, got 7` | Inspect the failing assertion and the logic producing the actual value. |
| `BUILD_COMPILATION` | `SyntaxError: '(' was never closed` | Inspect the indicated source location and correct the syntax issue. |

These examples are diagnostic indicators, not exhaustive pattern definitions or proof of root cause.

## 5. Annotation Procedure

1. Confirm the repository, run ID, job ID, and failed step.
2. Verify that the available log belongs to the corresponding run and job.
3. Identify the decisive diagnostic line or lines.
4. Record the original log line numbers.
5. Assign one failure-family label only when its inclusion criteria are supported by the evidence.
6. Otherwise, return `INSUFFICIENT_EVIDENCE` and document the reason.
7. Keep the failure-family prediction separate from suggested investigative next steps.

## 6. Pilot Annotation Principles

- Use one primary observable failure-family label per annotated failed step.
- Prefer specific diagnostic evidence over generic failure messages.
- Do not infer a failure family from a workflow or job name alone.
- Do not treat a suggested next step as a verified correction.
- Preserve the original diagnostic line numbers for traceability.
- Record missing, truncated, unsupported, and unrecognised logs distinctly wherever the available metadata permits.

## 7. Pilot Limitations

The initial examples come from intentionally failing, controlled GitHub Actions workflows.

Their labels are known from the deliberately introduced failure conditions. They are useful for validating evidence extraction, label definitions, and demonstration outputs.

However, three controlled examples do not constitute an independently sampled benchmark and cannot establish classifier generalisation to real-world CI/CD failures.

The taxonomy may need refinement as additional repositories, workflows, programming languages, build tools, and naturally occurring failures are examined.