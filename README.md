# Fullauto-Typography-Tools

A set of tools for connecting an agent to Adobe InDesign, with macOS routes and a Windows COM route. See each route's documented validation scope.\
Adobe UXP Developer Tools connecting route included in InDesign-Bridge; recommended.

A skill establishes paragraph-level typography settings, reviews composed pages, and refines the typography of Latin-script books (English, French, German, Latin, and other languages written in the Latin alphabet) the way a careful typesetter would. It works on the real document, follows your house rules, and logs every change it makes.

Skill folder: [`latin-book-typography/`](latin-book-typography/)\
Indesign-Bridge-folder： [`indesign-bridge`](indesign-bridge/)

Planned:\
Rich-image book layout\
Typeface recommendations and commercial use checking


---

## 1. What this skill does

Long documents pick up small typographic faults that are easy to miss and tedious to fix by hand: a single word left alone on the last line of a paragraph, a lone line stranded at the top or bottom of a page, loose or tight spacing, chapters starting on the wrong side of a spread, page numbers that no longer match the contents page. This skill finds these faults in the composed pages and fixes them, or reports them if you only want a review.

What makes it different from a generic "check my layout" prompt:

- **Approved body-text settings stay locked.** The skill records the body font, size, leading, indents, and paragraph spacing before editing. It uses permitted adjustments such as hyphenation, spacing, and pagination.
- **It does not rewrite your text.** Wording, spelling, names and numbers stay as they are. Only clearly accidental punctuation, whitespace and line-break faults are repaired, and each repair is logged with its location and before/after value.
- **Systematic settings come first.** Academic final-publication body text, or an explicit justification request, uses the justified preset. Flush-left book body text uses a separate preset. Both work through role-based Paragraph Styles, before local repairs.
- **Prevention precedes tracking.** Start/End keeps of two lines address widows and orphans; a No Break character style applied through a paragraph-end GREP Style binds the final two words to reduce runts. Protected-term rules handle approved names and phrases. Every change is checked for reflow and overset.
- **Spacing decisions come from your actual font.** A bundled script measures the font file to choose the kerning mode and to set how far tracking may move in each direction. Local fixes stay inside that budget, so a tightly fitted serif is treated more carefully than an open sans.
- **Review comes first.** Unless you ask for edits, it only inspects and reports, giving the page, the text range, the evidence and the proposed fix for each problem.
- **The report identifies checks that could not be completed.** It gives the reason, such as missing fonts, a PDF without its source document, or a connection that cannot inspect the composed layout.

## 2. Demo

![Runt, widow and orphan, each removed with −4/1000 em tracking](assets/demo/demo.gif)

This demo shows the final tracking refinement, after paragraph settings and prevention have been checked. Tracking is reserved for defects that remain; it is not the first remedy.

Three defects illustrated in the demo:

1. **Runt** – one word alone on the last line of a paragraph. Tracking of −4/1000 em on the paragraph pulls the word back up.
2. **Widow** – the last line of a paragraph alone at the top of the next page. Tightening an earlier paragraph saves one line, and the widow rejoins its paragraph.
3. **Orphan** – the first line of a paragraph alone at the foot of a page. Saving a line higher up the page lifts the paragraph's second line up to join it, so two lines stand before the page turn.



## Paragraph presets and prevention

The skill has **Academic** and **Aesthetic** purpose branches. Academic final-publication body text defaults to justification with the last line left aligned; Aesthetic body text follows the user’s direction and otherwise defaults to flush left. An explicit alignment request takes precedence. These are house starting points, applied only within the authorized editing scope and without overriding locked specifications.

| Setting | Justified body | Flush-left book body |
| --- | --- | --- |
| Composer | Adobe Paragraph Composer | Adobe Single-line Composer |
| Word spacing, min / desired / max | 80–85 / 100 / 115–120% | 100 / 100 / 100% |
| Letter spacing, min / desired / max | −3 / 0 / 3% | 0 / 0 / 0% |
| Glyph scaling, min / desired / max | 98 / 100 / 102% | 100 / 100 / 100% |
| Minimum word length for hyphenation | 6–7 letters | 7–8 letters |
| Letters before / after a hyphen | 3 / 3 | 3–4 / 3 |
| Consecutive hyphen limit | 2 | 1–2 |
| Rag control | Better Spacing ↔ Fewer Hyphens slider; begin at the midpoint | Enable Balance Ragged Lines; choose the Hyphenation Zone for the actual column width |

For an unconfigured justified style, start with word spacing at **85 / 100 / 115%** and widen the range only after inspecting the composition. Both presets disable hyphenation of capitalized words, the last word, and across columns. Narrow columns need different visual trials from wide book columns. See the [complete paragraph presets](latin-book-typography/references/paragraph-presets.md) for zone ranges, slider guidance and trial procedures.

**First solution for widows, orphans and runts:**

1. In the body Paragraph Style’s Keep Options, enable Keep Lines Together at the start/end, with **Start: 2; End: 2**.
2. Create a Character Style with only **No Break** enabled, then apply it through a body Paragraph Style GREP rule to the final two words: `\S+\s+\S+$`. Inspect whitespace and intentional-break matches; a constrained ordinary-space variant is documented in the guide.
3. Add protected-name or fixed-term rules only for the agreed terms. For words that may wrap at phrase spaces but must not hyphenate internally, use an appropriate dictionary exception or an authorized leading discretionary hyphen.
4. Recompose and check the actual pages for overset, loose lines, rag gaps and pagination changes. Resolve permitted structural remedies before the final tracking pass.

No Break spans must fit the column. A successful rule match does not guarantee good composition. See [line-break prevention](latin-book-typography/references/line-break-prevention.md) for GREP alternatives, dictionary scope, invisible-character logging and verification.

These additions are skill instructions and reference guidance. They do not add an automatic preset script or new MCP tools. The current MCP bridge supports inspection and guarded tracking edits; Paragraph Style and GREP setup requires an authorized native JSX/UXP/COM route or manual configuration. The new presets and prevention rules have not yet been qualified in a live InDesign session.

## 3. What it is for, and which software it supports

**Good for**

- Final typesetting for academic books, monographs, theses, and design-led books. The skill asks which one you are making, because they follow different alignment and page conventions.
- Removing widows, orphans, and runts; checking rivers, hyphenation, justification, kerning and tracking.
- Book structure: right-hand (recto) chapter starts, Roman front-matter and Arabic body page numbering, headings kept with their text, and a final check of every contents-page entry against the real page numbers.
- Cleaning up manuscripts: straight quotes used as quotation marks, stray leading spaces, and paragraph marks left after every line of text pasted from a PDF.
- Pre-flight checks for a print-ready PDF.

**Not for**

- Rewriting or Proofreading 
- LaTeX documents. Support is planned.
- Typesetting Chinese, Japanese, Korean or other non-Latin scripts. Such text can appear in the book; the skill leaves it unchanged and lists it in the report.

**Software**

| Application | Status |
| --- | --- |
| Adobe InDesign (INDD, IDML) | Inspection and edits through a local MCP connection, ExtendScript (JSX) jobs, a UXP bridge or Windows COM. macOS testing used InDesign 2026 (21.2); see the [Windows COM guide](indesign-bridge/com/README.md) for its validation scope. |
| PDF or screenshots | Review only. Visible layout can be checked; native settings cannot. |

## 4. Installation and requirements

### Install

Choose one installation method.

1. **Ask your agent**

   In Claude Code, Codex, or your agent, say:

   ```text
   Install this package: https://github.com/chungkwan24/Fullauto-Typography-Tools
   ```

2. **Use the `skills` CLI**

   Run this command with the [skills](https://www.npmjs.com/package/skills) CLI:

   ```bash
   npx skills add chungkwan24/Fullauto-Typography-Tools
   ```

3. **Install manually**

   Clone the repository:

   ```sh
   git clone https://github.com/chungkwan24/Fullauto-Typography-Tools.git
   ```

   From the same directory, use the command for your shell. Replace `.agents/skills` with your agent’s skills directory.

   **Bash (macOS or Linux)**

   ```bash
   cp -r Fullauto-Typography-Tools ~/.agents/skills/
   ```

   **PowerShell (Windows)**

   ```powershell
   xcopy "Fullauto-Typography-Tools" "$env:USERPROFILE\.agents\skills\Fullauto-Typography-Tools" /E /I
   ```

   For a project-only install, copy the folder into your agent’s skills directory inside the project.

### Requirements

- **Claude Code**, or another agent that loads `SKILL.md` skills. Interface metadata for Codex is included in `agents/openai.yaml`.
- **Python 3.10 or later** for the bundled scripts.
- **fontTools** for font profiling: `python3 -m pip install fonttools`. Without it the skill falls back to a conservative spacing budget and says that the font was not measured.
- **Adobe InDesign** with your document open, plus one way for the agent to reach it:

| Route | What you need | Typical use | Setup and limitations |
| --- | --- | --- | --- |
| Adobe UXP (MCP) | A Mac with InDesign, Adobe UXP Developer Tools, and the Python package `mcp==1.30.0`. | Repeated layout inspection and tracking adjustments. | Requires a one-time connection setup. You may need to reload the plug-in in UXP Developer Tools. Tested on macOS. |
| JSX scripts (macOS) | A Mac with InDesign. | One-off edits and read-only inspection without setting up MCP. | Each inspection pass requires a separate script run. |
| COM (Windows) | Windows, an already-running InDesign, Python 3.10+ and pywin32. | Read-only discovery/probing and authorized, document-guarded JSX execution. | No UXP plugin or UXP Developer Tool required. Resolve the running version and probe it before editing; see [setup and limits](indesign-bridge/com/README.md). |

The MCP server and its InDesign plugin are not inside the skill folder. They live in [`indesign-bridge/`](indesign-bridge/README.md) at the top of this repository, so several skills can share one connection. Keep a clone of the repository for them; copying only the skill folder is enough for the JSX and manual routes. The MCP route needs a one-time pairing between the agent and InDesign. Ask the agent to "set up the InDesign MCP connection" and it will walk you through it; the full steps are in [`references/indesign-mcp.md`](latin-book-typography/references/indesign-mcp.md).

## 5. How to use it

Open your document in InDesign and describe the job. You do not need the word "typography"; mentioning widows, kerning, page numbers, a print PDF or your INDD file is enough. Requests in other languages work too, and the skill replies in the language you write in.

```text
Review the typography of Atlas.indd. It's an academic monograph going to print.
```

```text
Fix the widows, orphans and runts in chapters 2 to 4 on a working copy. Don't touch the body specs.
```

```text
I've finished editing. Check the contents page and the page numbering before I export the PDF.
```

```text
帮我检查这本英文书的排版，只出报告，先不要改。
```

**What happens next**

1. **Intake.** On a new project it asks its questions in one message: academic or design-led, digital PDF or printed book, facing pages, and whether to review, edit a working copy or edit the file itself.
2. **Baseline.** It records the approved body specifications and leaves them alone from then on.
3. **Audit.** It checks the selected paragraph preset, Keep Options, GREP protection and actual composed pages, then lists each problem with its page, text range, evidence and proposed fix.
4. **Edit (only if you ask).** Repair authorized text faults, establish the permitted paragraph preset and style-based prevention, then recompose and inspect. Resolve permitted pagination and geometry changes before the layout freeze. Whole-line tracking is the final refinement for residual defects, once wording, headings, frames and page-count decisions are settled.
5. **Delivery.** In Review mode, you receive a findings report. In Edit mode, you receive the edited document, a change log, and a status report covering applied changes, completed checks, and items for your review.

**Modes.** *Review* (the default) never changes the document. *Edit* changes only what you authorised. *Pause* stops all changes until you resume. Installing or discussing the skill never starts editing.

## License

MIT License

Copyright (c) 2026 Yijun Zhong

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
