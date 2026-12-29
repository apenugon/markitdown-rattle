# markitdown-rattle

**Zero-Python, formally verified `markitdown` & `markitdown-mcp` replacement** in one **399 KB** statically linked x86-64 Linux binary written in [Rattle](https://github.com/rattle-foundation/rattle) + AnTT.

Convert **DOCX, XLSX, PPTX, HTML, CSV, TSV, JSON, and PDF** into clean GitHub-Flavored Markdown in **~0.1 ms** — either via CLI or as a **native `--mcp` Model Context Protocol stdio server** for Claude Desktop, Cursor, Windsurf, and AI coding agents — with a pure-Rattle ZIP + RFC 1951 DEFLATE (fixed & dynamic Huffman) decoder, zero Python/Node/C dependencies, and **AnTT-proved zip-bomb & XXE rejection** built into the core crate.

[![Built with maraca](https://img.shields.io/badge/built%20with-maraca-f5b82e)](https://github.com/apenugon/maraca)
[![maraca.dev markitdown_rattle_core proof](https://maraca.dev/badge/markitdown_rattle_core.svg)](https://maraca.dev/#/seeds/markitdown_rattle_core)
[![maraca.dev markitdown_rattle_core couplet](https://maraca.dev/badge/markitdown_rattle_core-couplet.svg)](https://maraca.dev/#/seeds/markitdown_rattle_core)
[![maraca.dev markitdown_rattle proof](https://maraca.dev/badge/markitdown_rattle.svg)](https://maraca.dev/#/seeds/markitdown_rattle)

---

## Install & Quickstart

### Option 1: Prebuilt Static Linux Binary (399 KB, zero dependencies)

```bash
curl -fsSL https://github.com/apenugon/markitdown-rattle/releases/download/v0.2.1/markitdown-rattle-x86_64-linux -o markitdown-rattle
chmod +x markitdown-rattle
./markitdown-rattle examples/quarterly_report.docx
```

### Option 2: Install from Source via `maraca`

```bash
maraca install markitdown_rattle
# or add the verified core crate with upstream cargo-rattle (built-in maraca index):
cargo rattle add markitdown_rattle_core --index maraca
markitdown_rattle examples/metrics.xlsx
```

### CLI Usage

```text
markitdown_rattle <FILE> [-o OUTPUT.md] [--bench N]
markitdown_rattle --batch <DIR>
markitdown_rattle --mcp
```

---

## Native MCP Server (`--mcp`, Drop-In `markitdown-mcp` Replacement)

Run `markitdown-rattle --mcp` as a zero-dependency Model Context Protocol (JSON-RPC 2.0 stdio, `2024-11-05` / `2025-03-26`) server — **no Python, no `uvx`, no 250 MB virtualenv**, sub-millisecond startup, and every document runs through the AnTT-proved zip-bomb & XXE guards.

### Claude Desktop / Cursor / Claude Code Config

```json
{
  "mcpServers": {
    "markitdown": {
      "command": "/usr/local/bin/markitdown-rattle",
      "args": ["--mcp"]
    }
  }
}
```

### Exposed MCP Tools

- **`convert_to_markdown`** — accepts `uri` (`file://...` URI or local path) **or** inline `data_base64` + `filename`. Returns clean GFM Markdown (`isError: false`), or rejects zip bombs / XXE payloads (`isError: true`).
- **`convert_batch`** — accepts `directory` and converts every supported document in one sub-millisecond call.

---

## Live Output Examples

### Real DEFLATE-Compressed `.docx` → Markdown

```markdown
# Q4 Engineering Summary

Migrated document ingestion to a 362 KB formally verified Rattle binary with zero Python runtime overhead.

## Key Highlights

- Sub-millisecond cold-start conversions

- AnTT-proved zip-bomb and XXE rejection
```

### Real DEFLATE-Compressed `.xlsx` → GFM Table

```markdown
| Component | Latency_ms | Verified |
| - | - | - |
| markitdown-rattle | 0.4 | Yes |
| Python baseline | 48.0 | Yes |
```

### Adversarial Security Fixtures (Actively Rejected)

```text
$ ./markitdown-rattle examples/zip_bomb.docx
markitdown_rattle: examples/zip_bomb.docx: security: zip bomb rejected (expansion ratio > 100x or > 64 MB)
# exit code 1

$ ./markitdown-rattle examples/xxe_attack.docx
markitdown_rattle: examples/xxe_attack.docx: security: XXE rejected (<!DOCTYPE / <!ENTITY / entity expansion)
# exit code 1
```

---

## Benchmarks

Median cold-start end-to-end CLI conversion latency (`bench/compare_markitdown.py`, AMD Ryzen Threadripper PRO 9955WX, 15 runs, comparing `markitdown-rattle` static ELF against Python 3 stdlib `zipfile`+`xml.etree` / `html.parser` / `csv`):

| Fixture | `markitdown-rattle` | Python stdlib | Speedup |
| --- | :---: | :---: | :---: |
| `quarterly_report.docx` (DEFLATE) | **0.13 ms** | 18.28 ms | **141.0× faster** |
| `article.html` | **0.11 ms** | 13.34 ms | **125.8× faster** |
| `benchmarks.csv` | **0.10 ms** | 11.07 ms | **106.8× faster** |

Core security guard microbenchmarks (`0.43–1.75 ns/op`) are published live on [maraca.dev/#/seeds/markitdown_rattle_core](https://maraca.dev/#/seeds/markitdown_rattle_core).

---

## Formal Verification Scope (Honest Accounting)

See [PROOFS.md](PROOFS.md) for the complete trust boundary:

- **`crates/markitdown_rattle_core` (`★ FULL SPEC`, 12/12 `#[total]` public functions, 0 axioms, 0 holes):**
  - 100% value-level AnTT specification equivalence (`specs/Lib.antt` + `proofs/Lib.antt`)
  - **Couplet uniqueness:** `12/12 ONE-LINER` (`0` loose, `0` impossible) via `notrabbits/rattle-couplet`
  - Proves zip-bomb ratio/64 MB cap (`zip_bomb_ratio_guard`), EOCD/local-header/entry-count bounds, XXE/DOCTYPE/entity rejection (`xml_doctype_xxe_reject_guard`, `xml_nesting_depth_guard`, `xml_entity_expansion_guard`), DEFLATE back-reference window bounds (`deflate_window_dist_guard`), CSV cell bounds, PDF xref bounds, UTF-8 lead-byte length, and Markdown escaping classification.
- **Root `markitdown_rattle` binary (`proved = true`, 0 axioms, 0 holes, 13/13 tests):**
  - Formally proved memory-safe, bounds-safe, and free of undefined behavior across ZIP/DEFLATE/XML/DOCX/XLSX/PPTX/HTML/CSV/JSON/PDF parsing.
  - Full OOXML/HTML/PDF format fidelity and OS filesystem IO (`#[unconfined]`) are outside the AnTT kernel and verified by tests + real fixtures in `examples/`.

---

## License

Apache-2.0 — see [LICENSE](LICENSE).
