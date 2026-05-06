# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build & Convert

```bash
python3 md2beamer.py                                          # default: md_template/main.md → tex_template/main.tex
python3 md2beamer.py --md path/to/file.md --tex path/to/file.tex  # custom paths
```

To compile the generated LaTeX (requires TeX Live with ctex + Noto Sans CJK SC):
```bash
cd tex_template
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```

## Project Structure

- `md_template/main.md` — source content in custom markdown-like syntax
- `tex_template/main.tex` — generated LaTeX Beamer output
- `tex_template/berry.sty` — style/theme package (Madrid theme, lstset, footline, section pages)
- `tex_template/refs.bib` — BibTeX bibliography entries
- `md2beamer.py` — the converter script

## Architecture

The workflow is: edit `md_template/main.md` → run `python3 md2beamer.py` → compile `tex_template/main.tex`.

Style is separate from content: `berry.sty` controls all visual appearance; the generated `.tex` only contains slide content.

## Custom Markdown Syntax

See the docstring at the top of `md2beamer.py` for the full syntax reference. Key constructs:

```
# Section Title               → \section{}
## Frame Title {#label}       → \begin{frame}{}  + \label{} optionally
## [fragile] Title             → \begin{frame}[fragile]{}
**bold**  *italic*  ++underline++  ==alert==
`code`                        → \texttt{} (auto-escapes braces and backslash)
~footnote~                    → \footnote{}
[@cite]                       → \cite{}
$$ math $$ {#eq:label}        → display math with optional equation label
![caption](path){w=0.4 #fig}  → figure with \includegraphics (w= auto-appends \textwidth)
| col1 | col2 |               → pipe table → \tabular
: caption {#tab:label}        → table caption with label
@block Title ... @            → beamer block environments (@block/@alertblock/@exampleblock)
@columns [T] @column {0.45} ... @  → two-column layout
@center ... @                 → center environment
@bibliography [style] [file]  → references frame
<!-- titlepage -->            → title frame with \titlepage
<!-- toc -->                  → table of contents frame
+-> at start of list item     → overlay spec [<+->] on itemize
```

Button link for cross-references: `[text](#label){.button}` → `\hyperref[label]{\beamergotobutton{text}}`

## Key Packages

- `ctex` — Chinese typesetting
- `listings` / `xcolor` — code highlighting (configured in `berry.sty`)
- `booktabs` — professional tables
- `hyperref` — clickable cross-references and PDF links
