# Initial Observable Failure-Family Label Guide

This is a conservative, pilot-stage taxonomy. Labels describe the **observable failure signature**, not verified root cause.

| Label | Include when | Exclude / caution |
|---|---|---|
| `DEPENDENCY_RESOLUTION` | Installer/package manager explicitly cannot find, resolve, or satisfy a named package/version, or reports a dependency conflict. | Do not use merely because a generic setup step failed. |
| `TEST_ASSERTION` | A test executes and reports an assertion mismatch or failed expectation (for example, expected vs actual). | Do not use for test discovery, environment setup, or compilation errors before tests execute. |
| `BUILD_COMPILATION` | Compiler, interpreter syntax check, bundler, or build tool reports a source/build compilation error. | Do not use for dependency download failures unless compilation itself is the decisive failure. |
| `INSUFFICIENT_EVIDENCE` | Log missing, empty, truncated before decisive output, unrelated to failed step, or signals conflict. | Never force a category based only on workflow conclusion or step name. |

## Annotation procedure
1. Confirm repository, run ID, job and failed step.
2. Check that the log belongs to that run/job/step.
3. Identify the decisive line(s); record original line number(s).
4. Apply one category only when the inclusion condition is supported.
5. Otherwise assign `INSUFFICIENT_EVIDENCE` and state why.
6. Keep the label separate from any suggested next investigative check.

## Pilot limitation
The controlled workflows intentionally induce known failures. Their labels are useful for parser and demonstration checks, but they do not constitute an independently sampled benchmark or evidence of generalisation.
