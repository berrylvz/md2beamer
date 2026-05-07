# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Workflow

```
md_template/main.md  ──[python3 md2beamer.py]──►  tex_template/main.tex  ──[xelatex × 2 + bibtex]──►  PDF
```

## Commands

```bash
python3 md2beamer.py                                    # default convert
python3 md2beamer.py --md path/to/file.md --tex path/to/file.tex  # custom paths

cd tex_template && xelatex main.tex && bibtex main && xelatex main.tex && xelatex main.tex
```

## Key Architecture

- **`md2beamer.py`** — single-file state-machine converter (no 3rd-party deps). Uses regex-based YAML front matter parsing, math placeholder protection, stack-based list nesting, and `@`-prefixed div directives for block environments.
- **`md_template/main.md`** — source content in a custom markdown-like syntax
- **`tex_template/berry.sty`** — visual style (Madrid theme, listings colors, footline, section title pages); content and style are fully separated

## Syntax Quick Reference (→ LaTeX)

| Input | Output |
|-------|--------|
| `@titlepage` | `\begin{frame} \titlepage \end{frame}` |
| `@toc` | `\tableofcontents` (inside frame) or standalone frame |
| `# Title` | `\section{Title}` + auto section page (defined in berry.sty) |
| `## Title {#label}` | `\begin{frame}{Title}` + `\label{label}` |
| `## [fragile] Title` | `\begin{frame}[fragile]{Title}` |
| `**bold**` / `*italic*` / `++underline++` / `==alert==` | `\textbf{}` / `\textit{}` / `\underline{}` / `\alert{}` |
| `` `code` `` | `\texttt{}` (braces/backslash auto-escaped) |
| `~footnote~` | `\footnote{}` |
| `[@citekey]` | `\cite{citekey}` |
| `$E=mc^2$` / `$$...$$ {#eq:label}` | inline math / `equation` with optional `\label` |
| `![caption](path){w=0.4 #fig}` | `\includegraphics[width=0.4\textwidth]` + `\caption` + `\label` |
| `\| col1 \| col2 \|` | `\tabular` with booktabs |
| `: caption {#tab:label}` before a pipe table | `\caption{}` + `\label{}` |
| `` ```lang {caption=X} `` | `\begin{lstlisting}[caption=X]` |
| `@blk Title ... @` / `@alertblk` / `@exampleblk` | beamer `block` / `alertblock` / `exampleblock` |
| `@cols [T]` / `@col {0.45}` / `@` | `columns` environment (numeric width → `\textwidth`) |
| `@center ... @` | `center` environment |
| `@bibliography [unsrt] [refs]` | `\bibliographystyle{}` + `\bibliography{}` frame |
| `[text](#label){.button}` | `\hyperref[label]{\beamergotobutton{text}}` |
| `- item` / `1. item` | `itemize` / `enumerate` (2-space indentation = nesting) |
| `- +-> item` | overlay `[<+->]` on itemize (common overlay promotes to env level) |

## Key Packages

- `ctex` — Chinese typesetting
- `listings` + `xcolor` — code highlighting (configured in `berry.sty`)
- `booktabs` — professional tables
- `hyperref` — clickable cross-references
