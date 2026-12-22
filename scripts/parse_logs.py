#!/usr/bin/env python3
"""Parse downloaded GitHub Actions log ZIPs into redacted evidence excerpts."""
from pathlib import Path
import argparse, csv, re, zipfile

SECRET_PATTERNS = [
    (re.compile(r"(?i)(authorization:\s*bearer\s+)[A-Za-z0-9._~+/=-]+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(gh[pousr]_[A-Za-z0-9]{20,})"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"(?i)((?:api[_-]?key|access[_-]?token|password|secret)\s*[=:]\s*)['\"]?[^'\"\s,;]+"), r"\1[REDACTED]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]
SIGNALS = re.compile(r"(?i)(error|failed|failure|exception|assertion|traceback|no matching distribution|could not find|syntaxerror|expected .* got)")

def redact(text):
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text

def read_zip(path):
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():
            if name.endswith("/") or not name.lower().endswith((".txt", ".log", ".json", ".out")):
                continue
            try:
                raw = zf.read(name).decode("utf-8", errors="replace")
            except Exception:
                continue
            yield name, raw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Directory containing downloaded GitHub log ZIPs")
    ap.add_argument("--output", required=True, help="Output directory")
    args = ap.parse_args()
    src, out = Path(args.input), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for archive in sorted(src.glob("*.zip")):
        try:
            for member, raw in read_zip(archive):
                lines = raw.splitlines()
                hits = [i for i, line in enumerate(lines) if SIGNALS.search(line)]
                for i in hits:
                    lo, hi = max(0, i-2), min(len(lines), i+3)
                    excerpt = "\n".join(f"{j+1}: {redact(lines[j])}" for j in range(lo, hi))
                    rows.append({
                        "archive": archive.name,
                        "member": member,
                        "source_line": i+1,
                        "excerpt_redacted": excerpt,
                        "file_line_count": len(lines),
                    })
        except zipfile.BadZipFile:
            rows.append({"archive": archive.name, "member": "", "source_line": "", 
                         "excerpt_redacted": "UNREADABLE_OR_INVALID_ZIP", "file_line_count": ""})
    output = out / "evidence_inventory.csv"
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["archive","member","source_line","excerpt_redacted","file_line_count"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Archives found: {len(list(src.glob('*.zip')))}")
    print(f"Evidence excerpts: {len(rows)}")
    print(f"Output: {output}")

if __name__ == "__main__":
    main()
