
#!/usr/bin/env python3
"""Parse GitHub Actions log ZIPs into redacted diagnostic evidence."""

from pathlib import Path
import argparse
import csv
import re
import zipfile


SECRET_PATTERNS = [
    (
        re.compile(
            r"(?i)(authorization:\s*bearer\s+)[A-Za-z0-9._~+/=-]+"
        ),
        r"\1[REDACTED]",
    ),
    (
        re.compile(r"(?i)gh[pousr]_[A-Za-z0-9]{20,}"),
        "[REDACTED_GITHUB_TOKEN]",
    ),
    (
        re.compile(
            r"(?i)((?:api[_-]?key|access[_-]?token|password|secret)"
            r"\s*[=:]\s*)['\"]?[^'\"\s,;]+"
        ),
        r"\1[REDACTED]",
    ),
    (
        re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        ),
        "[REDACTED_EMAIL]",
    ),
]


# Specific diagnostic patterns only.
DIAGNOSTIC_SIGNALS = re.compile(
    r"(?i)("
    r"syntaxerror|"
    r"assertionerror|"
    r"traceback|"
    r"no matching distribution|"
    r"could not find a version|"
    r"modulenotfounderror|"
    r"importerror|"
    r"permission denied|"
    r"connection refused|"
    r"timed out|"
    r"fatal:|"
    r"##\[error\]"
    r")"
)


def redact(text):
    """Redact common secret-like values."""
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def read_zip(path):
    """Read relevant text log files, excluding GitHub system metadata."""
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():

            if name.endswith("/"):
                continue

            # system.txt contains runner/job metadata, not step diagnostics.
            if Path(name).name.lower() == "system.txt":
                continue

            if not name.lower().endswith(
                (".txt", ".log", ".json", ".out")
            ):
                continue

            try:
                raw = zf.read(name).decode(
                    "utf-8", errors="replace"
                )
            except Exception:
                continue

            yield name, raw


def classify_signal(line):
    """Identify specific diagnostic signals."""
    if DIAGNOSTIC_SIGNALS.search(line):
        return "DIAGNOSTIC_SIGNAL"

    return None


def group_hits(hits, max_gap=4):
    """Group nearby signal lines into consolidated excerpts."""
    if not hits:
        return []

    groups = [[hits[0]]]

    for hit in hits[1:]:
        if hit - groups[-1][-1] <= max_gap:
            groups[-1].append(hit)
        else:
            groups.append([hit])

    return groups


def main():
    ap = argparse.ArgumentParser()

    ap.add_argument(
        "--input",
        required=True,
        help="Directory containing downloaded GitHub log ZIPs",
    )

    ap.add_argument(
        "--output",
        required=True,
        help="Output directory",
    )

    args = ap.parse_args()

    src = Path(args.input)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    archives = sorted(src.glob("*.zip"))

    for archive in archives:
        try:
            for member, raw in read_zip(archive):
                lines = raw.splitlines()

                hits = [
                    i
                    for i, line in enumerate(lines)
                    if classify_signal(line)
                ]

                for group in group_hits(hits):
                    lo = max(0, group[0] - 2)
                    hi = min(len(lines), group[-1] + 3)

                    excerpt = "\n".join(
                        f"{j + 1}: {redact(lines[j])}"
                        for j in range(lo, hi)
                    )

                    rows.append({
                        "archive": archive.name,
                        "member": member,
                        "source_line": group[0] + 1,
                        "evidence_type": "DIAGNOSTIC_SIGNAL",
                        "signal_count": len(group),
                        "excerpt_redacted": excerpt,
                        "file_line_count": len(lines),
                    })

        except zipfile.BadZipFile:
            rows.append({
                "archive": archive.name,
                "member": "",
                "source_line": "",
                "evidence_type": "UNREADABLE_ARCHIVE",
                "signal_count": 0,
                "excerpt_redacted": "UNREADABLE_OR_INVALID_ZIP",
                "file_line_count": "",
            })

    output = out / "evidence_inventory.csv"

    fieldnames = [
        "archive",
        "member",
        "source_line",
        "evidence_type",
        "signal_count",
        "excerpt_redacted",
        "file_line_count",
    ]

    with output.open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Archives found: {len(archives)}")
    print(f"Evidence groups: {len(rows)}")
    print(f"Output: {output}")


if __name__ == "__main__":
    main()
