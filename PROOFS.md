# Formal Verification & Trust Boundary (`markitdown-rattle`)

`markitdown-rattle` separates its mathematically specified security & parser-guard core (`crates/markitdown_rattle_core`) from its whole-program memory-safe CLI converter (`src/`).

## 1. Core Library: `markitdown_rattle_core` (`★ FULL SPEC`)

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

## 2. Root Binary: `markitdown_rattle` (`proved = true`, 0 axioms, 0 holes)

- **Proved by Rattle + AnTT:** Every module (`src/zip.rt`, `src/deflate.rt`, `src/xml.rt`, `src/docx.rt`, `src/xlsx.rt`, `src/pptx.rt`, `src/html.rt`, `src/csv_json.rt`, `src/pdf.rt`, `src/util.rt`, `src/main.rt`) builds with `0 axioms`, `0 holes`, and `10/10` unit tests passing. All slice indexing, DEFLATE Huffman/LZ77 window accesses, XML scanning, and buffer operations are statically proved memory-safe and bounds-safe.
- **Outside the AnTT proof kernel (disclosed transparently):**
  - OS filesystem reads/writes and stdout/stderr (`#[unconfined]` in `src/main.rt`).
  - Complete RFC 1951 / OOXML / HTML5 / PDF 1.7 semantic equivalence beyond our 10 unit tests and 9 real fixtures (including `examples/zip_bomb.docx` and `examples/xxe_attack.docx`).
