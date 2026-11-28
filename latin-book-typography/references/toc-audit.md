# Read-only table-of-contents pagination audit

Use `scripts/audit_toc.py` to check existing TOC entries against a snapshot of the current composed document. It needs Python 3.10+ and only the standard library. It never connects to InDesign, changes text, updates a TOC, saves a document, exports PDF/IDML, or guesses page numbers from offsets.

The snapshot can come from an available native inspection route. For native UXP capture, the optional helper is `indesign-bridge/uxp-dev/collect_toc_snapshot.js` at the repository root. Keep connection code there, not in the typography skill. Do not start a second MCP server merely to run this audit.

## Run

```sh
python3 latin-book-typography/scripts/audit_toc.py \
  --snapshot /absolute/path/snapshot.json \
  --toc-pages 3-5 \
  --target-pages 1-2,6-80 \
  --output-prefix /absolute/path/check/contents
```

All range arguments are **physical page positions, cover=1**, independent of printed labels. Choose them for the actual document; none of the example numbers are defaults. Targets may include front matter before the TOC. If `--target-pages` is omitted, all captured non-TOC pages are searched. Requested pages must exist in the snapshot. The TOC pages are always excluded from target matching.

Outputs: `contents.json` with candidates, match evidence, unresolved cases, scope and warnings, plus a UTF-8 BOM `contents.csv` with a row for every parsed entry. Manuscript-derived spreadsheet cells beginning with formula characters are escaped in CSV; JSON retains original text.

Exit codes:

- **0:** every parsed entry matches its printed label, with no unparsed TOC lines or warnings.
- **1:** a useful report was written, containing mismatches, ambiguity, missing matches, unparsed lines or warnings. This is a findings result, not a program crash.
- **2:** invalid input/scope or a report-writing error; inspect stderr. The input is never overwritten.

## Snapshot input

Minimal synthetic example; labels are strings, not integers:

```json
{
  "schema_version": 1,
  "document": "Example.indd",
  "modifiedBefore": false,
  "modifiedAfter": false,
  "pages": [
    {"physical": 1, "label": "i", "frames": [{"id": 10, "story": 4, "text": "Contents"}]},
    {"physical": 2, "label": "1", "frames": [{"id": 11, "story": 5, "text": "Opening\rBody text.\r"}]}
  ],
  "entries": [{"title": "Opening", "page": "1"}]
}
```

Instead of `entries`, use `tocStories: [{"id": 4, "text": "Opening\t1\r..."}]`. TOC paragraphs are parsed using the last tab as the title/page separator; explicit dot leaders are also supported. Unknown lines are reported, never silently dropped. `--ignore-toc-line 'Contents'` can exclude an exact, inspected header line. With native CR paragraph boundaries, LF remains a forced break inside a heading; LF-only input is treated as one entry per line. Supply structured entries when an external exporter makes those boundaries ambiguous.

Use the native composed `page.name` as each page's `label`. Roman, Arabic and prefixed labels remain distinct; Roman `iv` is not treated as Arabic `4`. Numeric deltas are supplied only for plain ASCII Arabic labels. Repeated printed labels in different sections are allowed because physical positions remain separate.

Optional frame evidence for headings crossing a page/column/frame:

```json
{"id": 11, "story": 5, "text": "A long ", "start": 0, "end": 7,
 "starts_mid_paragraph": false, "ends_mid_paragraph": true}
```

Offsets use native story insertion-point indices. The following frame must have the same story, begin exactly at `end`, and explicitly say it starts mid-paragraph. Only then are fragments joined, and the heading is assigned to its original starting page. Do not invent offsets/flags from visual line breaks. Legacy snapshots without these fields can check frame-delimited exact text, but cannot prove cross-frame paragraph boundaries; the report labels their evidence `frame_delimited`. Supply native evidence or inspect unresolved headings rather than joining nearby text heuristically.

## Optional native UXP capture

Load the helper's function definition into an already authorized native UXP development context, then call it explicitly. Obtain the actual document and TOC story IDs from the current session's inspection; do not reuse IDs from another document or restart.

```js
// Synthetic IDs/ranges: replace with values inspected in this document.
collectTocSnapshot({
  document_id: 42,
  expected_name: 'Example.indd',
  toc_pages: [3, 4, 5],
  toc_story_ids: [100]
}).then(result => console.log(JSON.stringify(result))).catch(error => console.error(String(error)));
```

The helper refuses a name/ID mismatch, invalid ranges, an unrepresented requested TOC story, TOC gaps and a scope cut through a TOC paragraph. It captures normal document-page text frames, preserving exact native labels and frame-boundary evidence, and writes a new timestamped JSON file to the **plugin's private data folder**. Read/copy the returned path under the host's filesystem permissions; it does not grant broader filesystem access or register a new connection.

The capture does not recompose: it audits the composition currently visible in the host and does not force pending edits into a new layout. Do not edit the document while capturing. Before/after `modified` flags are a sanity signal, not proof that no concurrent edit occurred when the document was already dirty. A changed flag becomes a report warning. No save, close or force-quit recovery is part of this helper.

## Matching and review

1. Match full paragraph text after comparison-only normalization: Unicode compatibility forms, case, whitespace, typographic quote/dash variants, zero-width/BOM/soft-hyphen characters. A leading nonprinting U+0016 observed in native snapshots is ignored; interior controls and meaningful punctuation remain. The source is unchanged.
2. Keep all candidate physical pages. Ordinary prose substrings and fuzzy similarity never count as successful heading matches. A full matching paragraph is still text evidence, not proof of its semantic heading role; review the selected scope when body text repeats titles.
3. Resolve a repeated title only when surrounding **unique actual headings** establish one possible physical page. Within the same frame, paragraph order can narrow a shared-page boundary. Reading order between separate frames on a shared page is not invented. The claimed TOC number is used only for final comparison, never for selecting a candidate.
4. Report `correct`, `mismatch`, `ambiguous` or `not_found`; list unparsed lines separately. Out-of-order unique matches produce a warning. Do not force an answer because a candidate is near the original TOC page.

This checks **existing entries**, not whether every heading belongs in the TOC or whether the hierarchy is editorially appropriate. It does not prove visible folios use automatic page markers. It does not inspect parent-page-only headings, anchored/table text absent from the captured frames, image-only titles, unresolved generated text or overset text with no composed page. Supply trustworthy native evidence or report such cases as unresolved. Font substitution or stale composition can invalidate pagination even when the JSON parses correctly.

Keep snapshots and reports private: they may contain the full manuscript. Do not commit them, personal paths, tokens or document IDs as fixtures. The bundled tests use synthetic data.

## Validation scope

Run from the repository root:

```sh
python3 -m unittest discover -s latin-book-typography/scripts/tests -p test_toc.py -v
node indesign-bridge/uxp-dev/tests/toc_snapshot.test.cjs
```

The Python CLI was exercised against a private native 329-page snapshot containing 165 TOC entries; it reproduced the independently reviewed 32 matching/133 mismatching page references, with no unresolved entries. The reusable UXP helper has native-DOM mock tests; its refactored wrapper is not a new live-host qualification. Neither result establishes a whole-book visual preflight or authorization to update the TOC.
