
#!/usr/bin/env python3
"""Parse GitHub Actions log ZIPs into redacted diagnostic evidence."""

from pathlib import Path
import argparse
import csv
import re
import sys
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

SUPPORTED_EXTENSIONS = (".txt", ".log", ".json", ".out")


def redact(text):
    """Redact common secret-like values."""
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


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


def read_zip(path, stats):
    """Read supported text logs, excluding GitHub system metadata."""

    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():

            if name.endswith("/"):
                continue

            if Path(name).name.lower() == "system.txt":
                continue

            if not name.lower().endswith(SUPPORTED_EXTENSIONS):
                stats["unsupported_members"] += 1
                continue

            try:
                raw = archive.read(name).decode(
                    "utf-8",
                    errors="replace"
                )
            except (OSError, RuntimeError, KeyError, zipfile.BadZipFile):
                stats["unreadable_members"] += 1
                print(
                    f"WARNING: Could not read member "
                    f"'{name}' in '{path.name}'.",
                    file=sys.stderr,
                )
                continue

            yield name, raw


def main():
    parser = argparse.ArgumentParser(
        description="Extract redacted diagnostic evidence from GitHub Actions logs."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Directory containing downloaded GitHub log ZIPs",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output directory",
    )

    args = parser.parse_args()

    src = Path(args.input)
    out = Path(args.output)

    if not src.exists() or not src.is_dir():
        parser.error(f"Input directory does not exist: {src}")

    archives = sorted(src.glob("*.zip"))

    if not archives:
        parser.error(f"No ZIP archives found in input directory: {src}")

    out.mkdir(parents=True, exist_ok=True)

    rows = []
    stats = {
        "evidence_groups": 0,
        "unreadable_archives": 0,
        "unreadable_members": 0,
        "unsupported_members": 0,
    }

    for archive_path in archives:
        try:
            for member, raw in read_zip(archive_path, stats):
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
                        "archive": archive_path.name,
                        "member": member,
                        "source_line": group[0] + 1,
                        "evidence_type": "DIAGNOSTIC_SIGNAL",
                        "signal_count": len(group),
                        "excerpt_redacted": excerpt,
                        "file_line_count": len(lines),
                    })

                    stats["evidence_groups"] += 1

        except (zipfile.BadZipFile, OSError, RuntimeError) as error:
            stats["unreadable_archives"] += 1

            print(
                f"WARNING: Could not process archive "
                f"'{archive_path.name}': {error}",
                file=sys.stderr,
            )

            rows.append({
                "archive": archive_path.name,
                "member": "",
                "source_line": "",
                "evidence_type": "UNREADABLE_ARCHIVE",
                "signal_count": 0,
                "excerpt_redacted": "UNREADABLE_OR_INVALID_ZIP",
                "file_line_count": "",
            })

    fieldnames = [
        "archive",
        "member",
        "source_line",
        "evidence_type",
        "signal_count",
        "excerpt_redacted",
        "file_line_count",
    ]

    output = out / "evidence_inventory.csv"

    with output.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Archives found: {len(archives)}")
    print(f"Evidence groups: {stats['evidence_groups']}")
    print(f"Unreadable archives: {stats['unreadable_archives']}")
    print(f"Unreadable log members: {stats['unreadable_members']}")
    print(f"Unsupported log members: {stats['unsupported_members']}")
    print(f"Output: {output}")


if __name__ == "__main__":
    main()
