#!/usr/bin/env python3
"""
Zero-Dependency Static Alignment & Responsive Layout Checker.
Uses only built-in Python modules (re, pathlib, json, sys).
Scans .dart, .tsx, .jsx, .css, and .html files for mobile/APK layout anti-patterns.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAYOUT_JSON = ROOT / "shared" / "ui" / "layout.json"

EXTENSIONS = {".dart", ".tsx", ".jsx", ".css", ".html"}
IGNORE_DIRS = {"node_modules", ".next", "out", "build", ".git", "android", "venv"}

CHECKS = [
    (
        "AVOID_100VH",
        re.compile(r"\b(?:h-screen|min-h-screen|100vh)\b"),
        "Use 100dvh / min-h-[100dvh] instead of 100vh/h-screen for mobile browser & APK WebView address bars.",
    ),
    (
        "WIDE_FIXED_WIDTH",
        re.compile(r"\bw-\[(?:[4-9]\d{2}|[1-9]\d{3,})px\]"),
        "Fixed width >= 400px without responsive prefix can overflow mobile screens; use max-w-full or w-full md:w-[...].",
    ),
    (
        "OVERFLOW_HIDDEN_NO_SCROLL",
        re.compile(r"\bfixed\s+(?:inset-0|bottom-0|top-0)\b"),
        "Fixed full-bleed/edge container: ensure safe-area-inset padding for notched mobile devices.",
    ),
]


def scan_files():
    if LAYOUT_JSON.exists():
        layout = json.loads(LAYOUT_JSON.read_text(encoding="utf-8"))
        print(f"Loaded shared layout constants (grid={layout['grid_base_px']}px, mobile_max={layout['breakpoints']['mobile_max_px']}px)")

    findings = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in EXTENSIONS:
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue

        rel = path.relative_to(ROOT)
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, line in enumerate(lines, start=1):
            for code, pattern, message in CHECKS:
                if pattern.search(line):
                    findings.append((code, str(rel), idx, message))

    print(f"\nScanned project files. Found {len(findings)} alignment/layout issue(s):\n")
    for code, rel, idx, msg in findings[:40]:
        print(f"[{code}] {rel}:{idx} — {msg}")
    if len(findings) > 40:
        print(f"... and {len(findings) - 40} more.")

    return 0


if __name__ == "__main__":
    sys.exit(scan_files())
