# Systematic body paragraph presets

Apply these Phase A settings before the layout freeze and local runt/widow/orphan rescue. They are house starting points, not universal publisher specifications. Explicit project requirements take precedence. Preserve approved fonts, size, leading, indents and paragraph spacing. Academic final publication selects justified body text; an explicit request for justification selects the same preset in either purpose branch. Flush-left book body text, normally Aesthetic/nonacademic, selects the second preset.

Use named Paragraph Styles per body role, with based-on variants only where needed. Apply the styles to the intended body paragraphs; setting an unused style is insufficient. Exclude headings, poetry, tables, captions and other roles unless specifically included. Inspect style inheritance and local overrides; do not clear unrelated overrides or change a shared style without checking every range it affects. Review mode reports a proposed preset; only authorized Edit mode applies it. Log before/after settings and affected styles/ranges. Recompose and inspect actual pages, overset and pagination after every trial. Do not save the document without the task's save authorization.

Apply [Keep Options and GREP prevention](line-break-prevention.md) to both alignment presets before local tracking refinement.

## Justified body text

Justify with the final line left aligned, never force the last line to stretch. Use **Adobe Paragraph Composer**.

| Justification control | Minimum | Desired | Maximum |
| --- | --- | --- | --- |
| Word spacing | 80–85% | 100% | 115–120% |
| Letter spacing | −3% | 0% | 3% |
| Glyph scaling | 98% | 100% | 102% |

For an unconfigured style, begin with word spacing **85/100/115%**; widen toward **80/100/120%** only after inspecting composition. Record the selected triplet. Letter-spacing percentages are justification settings, not tracking values in 1/1000 em. Composer-controlled glyph scaling here is permitted; it is not permission to apply local horizontal-scale overrides.

Enable hyphenation with:

- Words with at least **6 or 7** letters (start at 6).
- After First **3**, Before Last **3**.
- Hyphen Limit **2** consecutive hyphenated lines.
- Disable **Hyphenate Capitalized Words**, **Hyphenate Last Word**, and **Hyphenate Across Column**.
- Hyphenation Zone: retain the default or use approximately **0.35 in / 25 pt** where applicable. Do not rely on this zone to control justified Paragraph Composer text; use the slider below.

Use **Better Spacing ↔ Fewer Hyphens** in Paragraph Style > Hyphenation:

- Start at the midpoint for ordinary wide book columns (roughly 60–75 characters per line).
- If there are too many hyphens, move 1–2 increments toward **Fewer Hyphens**. Avoid the extreme: whole long words can move to the next line and leave large word-space holes.
- For narrow columns, such as two-column text or pocket books, start one increment toward **Better Spacing**, allowing more hyphenation to improve spacing; try a second increment only if the composed result supports it.

Judge the rendered paragraph and spread, not just the count of hyphens. Record the slider position in the actual application's scale; do not guess a numeric DOM mapping from the visual direction.

## Flush-left book body text

Use **Adobe Single-line Composer**, left alignment, and enable **Balance Ragged Lines** under Indents and Spacing. The goal is to balance the rag against the number of hyphens.

| Justification control | Minimum | Desired | Maximum |
| --- | --- | --- | --- |
| Word spacing | 100% | 100% | 100% |
| Letter spacing | 0% | 0% | 0% |
| Glyph scaling | 100% | 100% | 100% |

Enable hyphenation with:

- Words with at least **7 or 8** letters (start at 7).
- After First **3 or 4** letters (start at 3), Before Last **3**.
- Hyphen Limit **1 or 2** (start at 1).
- Disable **Hyphenate Capitalized Words**, **Hyphenate Last Word**, and **Hyphenate Across Column**.

Choose the Hyphenation Zone from the actual column measure, not the page width:

| Column | Starting zone |
| --- | --- |
| Standard long-form column, 3.5–4.5 in, roughly 55–75 characters per line | Approximately 10–15% of the column width; normally 0.35–0.5 in (about 25–36 pt / 9–12 mm) |
| Narrow column, 1.5–2.5 in, such as multicolumn magazines or sidebars | 0.2–0.3 in (about 14–22 pt) |
| Alternative size-based starting point | 2.5–3.5 times the body size, expressed in points |

These are alternative starting heuristics, not simultaneous constraints. For an unconfigured style start at the lower end of the relevant range, then inspect. A large zone in a narrow column can leave deep gaps in the rag.

For a controlled visual comparison on an authorized working scope:

1. Temporarily try **0 pt** to see the most even rag that aggressive hyphenation can achieve.
2. Temporarily try **72 pt (1 in)** to expose deep rag gaps and line-length differences with much less hyphenation. This is a diagnostic trial, not a guarantee of no hyphens.
3. Compare **18, 24, 30 and 36 pt**, increasing by **6 pt**. Select a value only after both checks pass: no run of three or more consecutive hyphenated lines, and no abrupt deep notch or conspicuous hole at the right edge.

The Hyphen Limit already constrains consecutive hyphenated lines; that numerical condition alone does not validate the rag. Restore diagnostic extremes before keeping the selected result. If no trial works, report the unresolved tradeoff or propose authorized geometry changes; do not rewrite text or exceed locked specifications.

## Backend and verification limits

Composer names can be localized: resolve them against the installed application's composers rather than assigning an unverified English literal. Check that every requested control exists and reads back correctly on both styles and paragraphs. On a backend without these controls, report which settings cannot be enforced. PDF-only review cannot establish native style values.

The existing MCP bridge exposes inspection and guarded tracking edits, not arbitrary Paragraph Style mutation. Use an authorized JSX/UXP/COM route or manual style setup for this preset; do not claim that a tracking call applied it. This reference adds rules, not a new bridge tool. Rendered-page validation still requires InDesign; Linux unit tests cannot verify native composition.
