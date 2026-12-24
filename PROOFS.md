# Formal Verification & Trust Boundary (`markitdown-rattle`)

`markitdown-rattle` separates its mathematically specified security & parser-guard core (`crates/markitdown_rattle_core`) from its whole-program memory-safe CLI + MCP binary (`src/`), and explicitly bounds what sits outside the AnTT proof kernel.

## 1. Functionally Specified Core Library: `markitdown_rattle_core` (`★ FULL SPEC`)

Verified on `maraca.dev` with `0 axioms`, `0 proof holes`, `11/11` tests passing:

| Verification Gate | Result |
| --- | --- |
| Proof tier | **`★ FULL SPEC` (`12/12` public functions)** |
| Admitted axioms / `?` holes | **`0` axioms, `0` holes** |
| Couplet uniqueness (`rattle-couplet`) | **`12/12 ONE-LINER`** (`0` loose, `0` impossible) |
| Sandbox proof mutation testing | **`3/3` mutants killed** |
| Purity & termination | All 12 functions proved `#[total]` and pure (zero IO) |

### Proved Security & Bounds Guards (`crates/markitdown_rattle_core/specs/Lib.antt`)

1. `zip_bomb_ratio_guard(compressed, uncompressed, max_ratio)` — exact `uncompressed <= compressed * max_ratio && uncompressed <= 64_000_000`.
2. `zip_eocd_bounds_guard(file_len, eocd_off, cd_size, cd_off)` — exact EOCD and central-directory containment inside archive.
3. `zip_local_hdr_bounds_guard(file_len, off, name_len, extra_len, comp_size)` — exact local file header + payload containment.
4. `zip_entry_count_guard(entries, max_entries)` — bounded ZIP entry count budget.
5. `xml_doctype_xxe_reject_guard(is_doctype, is_entity, has_external_id)` — rejects any `<!DOCTYPE>` paired with `<!ENTITY>` or external IDs.
6. `xml_nesting_depth_guard(depth, max_depth)` — bounded XML nesting depth (`<= 512`).
7. `xml_entity_expansion_guard(expanded_bytes, max_bytes)` — bounded entity-expansion budget (billion-laughs immunity).
8. `deflate_window_dist_guard(dist, out_len, window_size)` — exact RFC 1951 LZ77 back-reference safety (`1 <= dist <= out_len && dist <= window_size`).
9. `csv_cell_bounds_guard(row, col, max_rows, max_cols)` — bounded CSV/TSV grid coordinates.
10. `pdf_xref_obj_bounds_guard(obj_off, file_len)` — bounded PDF object offset.
11. `utf8_lead_byte_len(b)` — exact RFC 3629 UTF-8 lead-byte sequence length (`0..=4`).
12. `md_escape_needed(b)` — exact Markdown control-character classification.

## 2. Application Binary Memory-Safety Checks: `markitdown_rattle` (`◐ Memory Safe (IO)`)

Matches the [live Maraca verification record](https://maraca.dev/api/v1/seeds/markitdown_rattle):

- **Proof tier:** `◐ Memory Safe (IO)` (`memory_safe_io`), `0/67` `full_spec` functional contracts on app-level functions, `0 axioms`, `0 proof holes`, **`13/13` unit tests passing** (10 document/security tests across `main.rt`, `csv_json.rt`, `pdf.rt` + 3 MCP JSON-RPC 2.0 tests in `mcp.rt`).
- **What Rattle + AnTT prove for the app binary:** Every module (`src/zip.rt`, `src/deflate.rt`, `src/xml.rt`, `src/docx.rt`, `src/xlsx.rt`, `src/pptx.rt`, `src/html.rt`, `src/csv_json.rt`, `src/pdf.rt`, `src/mcp.rt`, `src/util.rt`, `src/main.rt`) compiles and proves free of out-of-bounds slice indexing, unchecked integer/shift overflow, null dereferences, and undefined behavior, and links against the pinned `markitdown_rattle_core` dependency under the identical Rattle `0.1.0` compiler SHA-256 (`f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`).

## 3. Outside the AnTT Proof Kernel (Tested & Disclosed)

- **Filesystem and stdio I/O (`#[unconfined]`):** Reading/writing files (`convert_file`, `run_batch_bytes`, `read_path`, `main` in `src/main.rt`) and reading/writing MCP JSON-RPC 2.0 lines over stdin/stdout (`run_mcp_stdio`, `handle_mcp_line`, `handle_tool_call` in `src/mcp.rt`) are explicitly marked `#[unconfined]` and sit outside pure functional contracts.
- **MCP protocol semantics:** JSON-RPC 2.0 framing, `initialize`/`tools/list`/`tools/call` dispatch, `file://` URI decoding, and base64 decoding in `src/mcp.rt` are proved memory-safe and bounds-safe, and verified functionally by the 3 MCP unit tests plus live stdio integration checks — not by `full_spec` AnTT contracts.
- **Document format fidelity:** Full RFC 1951 / OOXML / HTML5 / PDF 1.7 rendering semantics beyond memory safety and the 12 core guards are checked by the 13 unit tests and the real fixtures in `examples/` (including `examples/zip_bomb.docx` and `examples/xxe_attack.docx`).
- **Upstream preview caveat:** Rattle `0.1.0` and AnTT are unaudited research previews; see `rattle-foundation/rattle` for upstream soundness status.

## 4. Reproducible Build & Release Provenance

Every tagged release (`v0.2.1+`) is built directly from the tagged commit in GitHub Actions ([`.github/workflows/release.yml`](.github/workflows/release.yml)) using the pinned Rattle `0.1.0` toolchain and `maraca.lock`, publishing both `markitdown-rattle-x86_64-linux` and `SHA256SUMS.txt`.

To reproduce locally on `x86_64-linux`:

```bash
curl -fsSL https://maraca.dev/install.sh | sh
maraca toolchain install 0.1.0
git clone https://github.com/apenugon/markitdown-rattle.git
cd markitdown-rattle
git checkout v0.2.1
maraca test --locked
maraca build --locked
sha256sum target/maraca/markitdown_rattle
```
