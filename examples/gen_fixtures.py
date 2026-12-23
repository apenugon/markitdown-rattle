#!/usr/bin/env python3
"""Generate real OOXML/HTML/CSV/JSON/PDF + adversarial zip-bomb & XXE fixtures
for end-to-end testing and benchmarking of markitdown-rattle."""

from __future__ import annotations

import struct
import zipfile
import zlib
from pathlib import Path


def build_stored_zip_bomb(out_path: Path, declared_uncompressed: int) -> None:
    """Create a real ZIP archive claiming >100:1 expansion ratio (zip bomb)."""
    name = b"word/document.xml"
    payload = b"<w:document><w:body><w:p><w:r><w:t>boom</w:t></w:r></w:p></w:body></w:document>"
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    dlen = len(payload)
    nlen = len(name)
    out = bytearray()
    out += b"PK\x03\x04" + struct.pack("<HHHHHIIIHH", 20, 0, 0, 0, 0, crc, dlen, declared_uncompressed, nlen, 0)
    out += name + payload
    cd_off = len(out)
    out += b"PK\x01\x02" + struct.pack("<HHHHHHIIIHHHHHII", 20, 20, 0, 0, 0, 0, crc, dlen, declared_uncompressed, nlen, 0, 0, 0, 0, 0, 0)
    out += name
    cd_size = len(out) - cd_off
    out += b"PK\x05\x06" + struct.pack("<HHHHIIH", 0, 0, 1, 1, cd_size, cd_off, 0)
    out_path.write_bytes(bytes(out))


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Real OOXML .docx (DEFLATE compressed)
    docx_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
        '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Q4 Engineering Summary</w:t></w:r></w:p>'
        '<w:p><w:r><w:t>Migrated document ingestion to a 362 KB formally verified Rattle binary with zero Python runtime overhead.</w:t></w:r></w:p>'
        '<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t>Key Highlights</w:t></w:r></w:p>'
        '<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>Sub-millisecond cold-start conversions</w:t></w:r></w:p>'
        '<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>AnTT-proved zip-bomb and XXE rejection</w:t></w:r></w:p>'
        '<w:tbl>'
        '<w:tr><w:tc><w:p><w:r><w:t>Metric</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Value</w:t></w:r></w:p></w:tc></w:tr>'
        '<w:tr><w:tc><w:p><w:r><w:t>Binary Size</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>362 KB</w:t></w:r></w:p></w:tc></w:tr>'
        '<w:tr><w:tc><w:p><w:r><w:t>Core Specs</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>12/12 Full Spec</w:t></w:r></w:p></w:tc></w:tr>'
        '</w:tbl>'
        '</w:body></w:document>'
    )
    with zipfile.ZipFile(out_dir / "quarterly_report.docx", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", docx_xml)

    # 2. Real OOXML .xlsx
    shared = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="6" uniqueCount="6">'
        '<si><t>Component</t></si><si><t>Latency_ms</t></si><si><t>Verified</t></si>'
        '<si><t>markitdown-rattle</t></si><si><t>Yes</t></si><si><t>Python baseline</t></si>'
        '</sst>'
    )
    sheet1 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
        '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c><c r="C1" t="s"><v>2</v></c></row>'
        '<row r="2"><c r="A2" t="s"><v>3</v></c><c r="B2"><v>0.4</v></c><c r="C2" t="s"><v>4</v></c></row>'
        '<row r="3"><c r="A3" t="s"><v>5</v></c><c r="B3"><v>48.0</v></c><c r="C3" t="s"><v>4</v></c></row>'
        '</sheetData></worksheet>'
    )
    with zipfile.ZipFile(out_dir / "metrics.xlsx", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("xl/sharedStrings.xml", shared)
        zf.writestr("xl/worksheets/sheet1.xml", sheet1)

    # 3. Real OOXML .pptx
    slide1 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<p:cSld><p:spTree><p:sp><p:txBody>'
        '<a:p><a:r><a:t>Architecture Overview</a:t></a:r></a:p>'
        '<a:p><a:r><a:t>Zero-Python document to Markdown converter in Rattle</a:t></a:r></a:p>'
        '</p:txBody></p:sp></p:spTree></p:cSld></p:sld>'
    )
    slide2 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<p:cSld><p:spTree><p:sp><p:txBody>'
        '<a:p><a:r><a:t>Security Guarantees</a:t></a:r></a:p>'
        '<a:p><a:r><a:t>Proved zip-bomb and XXE guards in markitdown_rattle_core</a:t></a:r></a:p>'
        '</p:txBody></p:sp></p:spTree></p:cSld></p:sld>'
    )
    with zipfile.ZipFile(out_dir / "architecture.pptx", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("ppt/slides/slide1.xml", slide1)
        zf.writestr("ppt/slides/slide2.xml", slide2)

    # 4. Rich HTML
    (out_dir / "article.html").write_text(
        "<!doctype html><html><head><style>body{color:red}</style><script>alert(1)</script></head>"
        "<body><h1>Verified Document Pipelines</h1>"
        "<p>Convert untrusted files to Markdown safely with <a href=\"https://maraca.dev\">maraca.dev</a>.</p>"
        "<ul><li>Zero Python runtime</li><li>AnTT-proved zip-bomb &amp; XXE guards</li></ul>"
        "<pre><code>markitdown_rattle report.docx</code></pre></body></html>",
        encoding="utf-8",
    )

    # 5. CSV & JSON
    (out_dir / "benchmarks.csv").write_text(
        'format,size_bytes,notes\ndocx,1240,"OOXML with headings, lists, tables"\nxlsx,980,"Shared strings + sheet1"\npdf,420,"Text layer Tj/TJ"\n',
        encoding="utf-8",
    )
    (out_dir / "config.json").write_text(
        '{"tool": "markitdown-rattle", "version": "0.1.0", "verified_core": true, "formats": ["docx", "xlsx", "pptx", "html", "csv", "json", "pdf"]}\n',
        encoding="utf-8",
    )

    # 6. Valid PDF with text layer
    (out_dir / "brief.pdf").write_text(
        "%PDF-1.4\n1 0 obj\n<< /Length 58 >>\nstream\nBT /F1 12 Tf (Verified PDF text extraction in Rattle) Tj ET\nendstream\nendobj\n%%EOF\n",
        encoding="utf-8",
    )

    # 7. Adversarial security fixtures
    build_stored_zip_bomb(out_dir / "zip_bomb.docx", 50_000_000)
    xxe_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<!DOCTYPE foo [ <!ENTITY xxe SYSTEM "file:///etc/passwd"> ]>'
        '<w:document><w:body><w:p><w:r><w:t>&xxe;</w:t></w:r></w:p></w:body></w:document>'
    )
    with zipfile.ZipFile(out_dir / "xxe_attack.docx", "w", compression=zipfile.ZIP_STORED) as zf:
        zf.writestr("word/document.xml", xxe_xml)


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent)
    print("Generated all 9 fixtures in examples/")
