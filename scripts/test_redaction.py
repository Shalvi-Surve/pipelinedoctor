
#!/usr/bin/env python3
"""Validate PipelineDoctor's synthetic secret redaction."""

from parse_logs import redact


def main():
    test_cases = [
        (
            "Authorization: Bearer abc123syntheticTOKEN",
            "Authorization: Bearer [REDACTED]",
        ),
        (
            "api_key=example-secret-value",
            "api_key=[REDACTED]",
        ),
        (
            "developer@example.com",
            "[REDACTED_EMAIL]",
        ),
    ]

    print("\n========== Redaction Validation ==========\n")

    passed = 0

    for original, expected in test_cases:
        actual = redact(original)

        if actual == expected:
            print("[PASS]", original, "->", actual)
            passed += 1
        else:
            print("[FAIL]", original)
            print("Expected:", expected)
            print("Actual:  ", actual)

    # Ensure useful diagnostic information survives redaction.
    diagnostic = "SyntaxError: '(' was never closed"
    actual_diagnostic = redact(diagnostic)

    if actual_diagnostic == diagnostic:
        print("[PASS] Ordinary diagnostic message preserved")
        passed += 1
    else:
        print("[FAIL] Diagnostic message was modified")

    print(f"\nResults: {passed}/4 tests passed")

    if passed != 4:
        raise SystemExit(1)

    print("Redaction validation successful.")


if __name__ == "__main__":
    main()
