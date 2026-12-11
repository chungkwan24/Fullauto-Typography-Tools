# Keep Options and GREP line-break prevention

This is the first solution for body-text widows, orphans and runts in both purpose branches, applied during Phase A with the alignment preset. Whole-line tracking is the final refinement for residual defects after prevention and permitted pagination/geometry remedies. Preserve approved specifications, role boundaries and authorization: Review mode proposes settings; Edit mode applies only within the agreed scope. Recompose and inspect actual pages after changes. A script or a matching regular expression alone cannot prove correct composition.

## 1. Keep Options: widows and orphans

In the body Paragraph Style > Keep Options (also available from the Paragraph panel menu), enable **Keep Lines Together**, choose **At Start/End of Paragraph**, and set **Start: 2 lines; End: 2 lines**. Do not choose All Lines in Paragraph for ordinary long body paragraphs.

This prevents a paragraph's first line remaining alone at the bottom of a column/page (orphan) and its last line appearing alone at the next column/page top (widow). It does not control the length of a final line inside a column. Short paragraphs may stay together as a consequence; inspect white space, forced breaks, keep chains, pagination and overset rather than assuming every move is desirable. Retain role-specific heading keeps.

## 2. Paragraph-end GREP Style: runts

Create or reuse a Character Style named **No Break**, with only **No Break** enabled. All other attributes must remain unspecified, including font, size, tracking, language and color; inspect its based-on inheritance too. Do not blindly reuse a same-named style with unrelated formatting.

In each intended body Paragraph Style > GREP Style, add a rule applying this character style to the final two words:

```regex
\S+\s+\S+$
```

This is the baseline pattern. InDesign GREP whitespace can include tabs and forced line breaks, so inspect matches in actual text, including trailing spaces, notes and intentional breaks. Where only ordinary interword spaces should be eligible, use this more constrained variant instead:

```regex
\S+ +\S+$
```

Do not replace manuscript spaces or forced breaks merely to make a pattern match. Avoid duplicate rules; preserve existing GREP styles and character emphasis. Test rule interactions and actual paragraph overrides. Applying No Break keeps the matched span together, including preventing hyphenation within it. It reduces single-word final lines but can cause loose preceding lines or overset when the span cannot fit.

For long final words (for example over 12 letters), inspect the result before retaining the binding. The optional pattern below protects the final **1–12 characters**, not the last two words and not necessarily a complete word:

```regex
.{1,12}$
```

Treat this as a visually tested alternative only. It can begin inside a word and is not equivalent to “bind only short final words.” Do not silently substitute it for the two-word rule or claim that it guarantees no runts. If a short-final-word-only policy is required, define its word/punctuation boundaries explicitly for the manuscript and test that separate pattern.

## 3. Repeated names and fixed terms

Reuse the No Break character style in an additional body Paragraph Style GREP rule for an explicit protected-term list. For example, case-sensitive:

```regex
\b(FOTILE|InDesign|MacBook Pro|New York)\b
```

These are examples, not a default list to impose on every book. Escape regex metacharacters in literal brands, model numbers, units and compounds; order overlapping alternatives longest first. Test complete-word boundaries against punctuation, hyphenated compounds and the manuscript's language. Do not assume `\b` implements the intended boundaries for every identifier or script. Use an explicit case-insensitive rule only when requested. Match multiword terms as written; if multiple space forms occur, define the permitted forms rather than rewriting them.

Protect only terms that fit the actual column measure. A span over roughly 20 letters is a warning to inspect, not a universal safe/unsafe cutoff: rendered width and the column decide. Long No Break phrases can produce overset. Narrow or remove the offending rule within the agreed policy, or report the conflict; never keep hidden overset just to satisfy a rule.

## 4. Dictionary control: forbid internal hyphenation, permit phrase wrapping

Use this when individual words must not hyphenate but spaces between words in a phrase may still wrap. In Edit > Spelling > User Dictionary, select the correct language and dictionary, inspect the hyphenation entry and add an explicit exception. InDesign uses tildes to mark permitted hyphenation points and a **leading tilde** to forbid hyphenation, for example `~Photography`. Do not rely on adding a plain word without tildes as proof that all dictionary hyphenation is disabled. An entry such as `Photo~graphy` marks a permitted break at that position; inspect the installed dictionary's displayed hyphenation points and verify actual composition.

Dictionary exceptions are language- and dictionary-dependent, can affect other documents, and may not travel with the file. Record their scope and verify them on the target machine. Do not silently change a user's global dictionary; use a document-scoped exception where supported, or propose the external change. A dictionary exception for one word does not bind a whole phrase across spaces.

## 5. Occasional word: leading discretionary hyphen

For a rare word that must not hyphenate internally, insert a **Discretionary Hyphen immediately before its first letter** via Type > Insert Special Character > Hyphens and Dashes > Discretionary Hyphen. InDesign treats the leading discretionary hyphen as a prohibition on internal hyphenation. This does not bind a multiword phrase across spaces. Prefer the menu when shortcuts differ by platform or keyboard layout.

This inserts an invisible character into the story. It requires authorized text transformation, must be logged with location and before/after context, and must be accounted for in content comparison. Avoid duplicate insertion on repeated passes; do not insert a visible hyphen or a nonbreaking hyphen as a substitute. Inspect hidden characters and actual wrapping afterwards.

## Verification and backend limits

Read back settings on both styles and actual paragraphs, including overrides. Inspect representative column/page transitions, all known problem locations and every long protected span; check for remaining runts, widows/orphans, loose lines, rag holes, missing content, overset and unintended pagination changes. Report sampling honestly. If the prevention rules conflict with a locked layout, report the tradeoff before changing protected specifications.

The current MCP bridge cannot create arbitrary styles, GREP rules or dictionary exceptions. Use an authorized native JSX/UXP/COM or manual route; do not describe a tracking tool call as style setup. PDF-only review cannot verify these native settings. Native behavior requires validation in InDesign; Linux regex checks do not qualify the InDesign GREP engine or composed output.
