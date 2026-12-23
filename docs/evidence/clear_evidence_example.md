# PipelineDoctor - Clear-Evidence Diagnostic Example

## 1. Example Information

| Field | Value |
|---|---|
| Repository | `Shalvi-Surve/pipelinedoctor` |
| Run ID | `51102132231` |
| Job ID | `157799805936` |
| Workflow | `01 - Dependency Resolution Failure` |
| Failed job | `dependency-failure` |
| Failed step | `Install intentionally unavailable package` |
| Log archive | `dependency-resolution.zip` |
| Log member | `0_dependency-failure.txt` |
| Expected failure family | `DEPENDENCY_RESOLUTION` |
| Evidence status | `USABLE` |

## 2. Extracted Diagnostic Evidence

Original log line numbers: 133-135

```text
133: ERROR: Could not find a version that satisfies the requirement
     pipelinedoctor-package-that-does-not-exist-987654321==9.9.9
     (from versions: none)

134: ERROR: No matching distribution found for
     pipelinedoctor-package-that-does-not-exist-987654321==9.9.9

135: ##[error]Process completed with exit code 1.

## 3. Interpretation

The log contains explicit package-resolution errors. The package installer could not find the requested package version, and the installation step terminated with a non-zero exit code.

This supports the DEPENDENCY_RESOLUTION failure-family label.

## 4. Suggested Investigation

- Verify that the package name is correct.
- Check whether the requested version exists.
- Confirm that the configured package registry or index is reachable.
- Review version constraints and package availability.

## 5. Limitations

This is a deliberately generated failure from a controlled GitHub Actions workflow in the PipelineDoctor repository. The category is supported by explicit log evidence and manual interpretation. It is not a prediction produced by a trained ML classifier, and it does not establish model accuracy or generalisation to real-world repositories.
