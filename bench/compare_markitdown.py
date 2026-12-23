#!/usr/bin/env python3
"""Head-to-head cold-start & throughput benchmark comparing markitdown-rattle
against Python stdlib document extraction (zipfile + xml.etree / html.parser / csv / json)."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


def bench_cmd(cmd: list[str], runs: int) -> float:
    times: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        times.append((time.perf_counter() - t0) * 1000.0)
    times.sort()
    return times[len(times) // 2]


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    binary = root / "target" / "maraca" / "markitdown_rattle"
    ex = root / "examples"
    if not binary.exists():
        print(f"Missing binary: {binary}", file=sys.stderr)
        return 1

    py_docx = (
        "import sys, zipfile, xml.etree.ElementTree as ET; "
        "zf=zipfile.ZipFile(sys.argv[1]); "
        "root=ET.fromstring(zf.read('word/document.xml')); "
        "print('\\n'.join(t.text for t in root.iter() if t.tag.endswith('}t') and t.text))"
    )
    py_html = (
        "import sys, html.parser; "
        "p=html.parser.HTMLParser(); "
        "p.feed(open(sys.argv[1]).read())"
    )
    py_csv = (
        "import sys, csv; "
        "rows=list(csv.reader(open(sys.argv[1]))); "
        "print('\\n'.join('| '+' | '.join(r)+' |' for r in rows))"
    )

    cases: list[tuple[str, list[str], list[str]]] = [
        ("quarterly_report.docx", [str(binary), str(ex / "quarterly_report.docx")], [sys.executable, "-c", py_docx, str(ex / "quarterly_report.docx")]),
        ("article.html", [str(binary), str(ex / "article.html")], [sys.executable, "-c", py_html, str(ex / "article.html")]),
        ("benchmarks.csv", [str(binary), str(ex / "benchmarks.csv")], [sys.executable, "-c", py_csv, str(ex / "benchmarks.csv")]),
    ]
    for label, rt_cmd, py_cmd in cases:
        rt_ms = bench_cmd(rt_cmd, 15)
        py_ms = bench_cmd(py_cmd, 15)
        sp = py_ms / rt_ms if rt_ms > 0.0 else 0.0
        print(f"{label:24s} | markitdown-rattle={rt_ms:5.2f} ms | python-stdlib={py_ms:6.2f} ms | speedup={sp:5.1f}x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
