#!/usr/bin/env python3
r"""md2beamer.py — Convert md_template/main.md → tex_template/main.tex

Usage:
    python md2beamer.py                              # default paths
    python md2beamer.py --md path/to/file.md          # custom input
    python md2beamer.py --tex path/to/file.tex        # custom output
    python md2beamer.py --md a.md --tex b.tex         # both custom

Syntax supported:
  YAML front matter           doc metadata
  @titlepage                 title frame
  @toc                       table of contents
  # Section                   \section{}
  ## Frame title              \begin{frame}{}
  ## [opts] Title {#label}    frame with options and label
  **bold**                    \textbf{}
  *italic*                    \textit{}
  ++underline++               \underline{}
  ==alert==                   \alert{}
  `code`                      \texttt{} (auto-escapes \{ \} \\)
  ~footnote~                  \footnote{}
  [@cite]                     \cite{}
  $...$ / $$...$$             inline / display math
  ![caption](path){w=0.4 #label}   figure with \includegraphics (w= auto-appends \textwidth)
  |...|                       tabular table
  : caption {#label}          table caption
  ```lang {opts}              lstlisting
  @blk Title                  beamer block environments (@blk/@alertblk/@exampleblk)
  @cols [T]                   columns environment
  @col {width}                \column{} (plain number auto-appends \textwidth)
  @center                     center environment
  @bibliography [sty] [f]     references frame
  [text](#label){.button}     \beamergotobutton hyperref
"""

import re
import sys
from pathlib import Path


# ─── Math / code protection ─────────────────────────────────────────────

def protect_math(text):
    """Replace $...$ spans with placeholders and return (text, dict)."""
    ph_map = {}
    def _repl(m):
        ph = f'\x00M{len(ph_map)}\x00'
        ph_map[ph] = m.group(0)
        return ph
    text = re.sub(r'\$[^\$]+\$', _repl, text)
    return text, ph_map


def restore_math(text, ph_map):
    for ph, orig in ph_map.items():
        text = text.replace(ph, orig)
    return text


# ─── Inline conversion ──────────────────────────────────────────────────

def conv_inline(text):
    """Convert inline Markdown → LaTeX within a paragraph."""
    # Protect math
    text, math_ph = protect_math(text)

    # Button: [text](#label){.button}
    text = re.sub(
        r'\[([^\]]+)\]\(#([^\)]+)\)\{\.button\}',
        r'\\hyperref[\2]{\\beamergotobutton{\1}}', text,
    )

    # Citation: [@ref]
    text = re.sub(r'\[@([^\]]+)\]', r'\\cite{\1}', text)

    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', text)

    # Italic (non-greedy, not adjacent to word chars to avoid _foo_)
    text = re.sub(r'(?<!\w)\*(?!\*)(.+?)(?<!\*)\*(?!\w)', r'\\textit{\1}', text)

    # Underline
    text = re.sub(r'\+\+(.+?)\+\+', r'\\underline{\1}', text)

    # Alert / highlight
    text = re.sub(r'==(.+?)==', r'\\alert{\1}', text)

    # Inline code: `...` → \texttt{...} with escaping
    def _code_repl(m):
        c = m.group(1)
        c = c.replace('\\', r'\textbackslash ')
        c = c.replace('{', r'\{')
        c = c.replace('}', r'\}')
        return r'\texttt{' + c + '}'
    text = re.sub(r'`([^`]+)`', _code_repl, text)

    # Footnote: ~text~
    text = re.sub(r'~([^~]+)~', r'\\footnote{\1}', text)

    text = restore_math(text, math_ph)
    return text


# ─── List processing ────────────────────────────────────────────────────

def _list_type(line):
    s = line.strip()
    if re.match(r'\d+\.\s', s):
        return 'enumerate', re.sub(r'\d+\.\s', '', s, count=1)
    if re.match(r'[-*]\s', s):
        return 'itemize', re.sub(r'[-*]\s', '', s, count=1)
    return None, s


def has_list_prefix(line):
    s = line.strip()
    return bool(re.match(r'(\d+\.|[-*])\s', s))


def process_list_group(lines):
    """Convert consecutive list lines to LaTeX itemize/enumerate.

    Indentation (2 spaces per level) controls nesting.
    Returns list of LaTeX lines.
    """
    # Parse each line into (level, type, overlay, text)
    items = []
    for line in lines:
        if not line.strip():
            items.append(None)  # blank separator
            continue
        indent = len(line) - len(line.lstrip())
        level = indent // 2
        t, text = _list_type(line)
        if t is None:
            continue
        # Check for overlay spec +->
        overlay = ''
        m = re.match(r'(\+->)\s*(.*)', text)
        if m:
            overlay = m.group(1)
            text = m.group(2)
        items.append((level, t, overlay, text))

    # Detect common overlay on first-level items
    first_level_items = [it for it in items if it is not None and it[0] == 0]
    common_overlay = ''
    if first_level_items:
        ov0 = first_level_items[0][2]
        if ov0 and all(it[2] == ov0 for it in first_level_items):
            common_overlay = ov0
            new_items = []
            for it in items:
                if it is None:
                    new_items.append(None)
                else:
                    lv, t, ov, txt = it
                    new_items.append((lv, t, '' if ov == common_overlay else ov, txt))
            items = new_items

    result = []
    stack = []  # (level, type)

    for it in items:
        if it is None:
            continue
        level, typ, ov, text = it

        # Close deeper levels (strictly deeper — same level stays open)
        while stack and stack[-1][0] > level:
            lv, lt = stack.pop()
            result.append('  ' * (lv + 1) + r'\end{' + lt + '}')

        # Open new level
        if not stack or stack[-1][0] < level:
            if level == 0 and common_overlay:
                opt = f'[<{common_overlay.replace(">","")}>]'
            else:
                opt = f'[{ov}]' if ov else ''
            result.append('  ' * (level + 1) + r'\begin{' + typ + '}' + opt)
            stack.append((level, typ))

        # Emit item
        result.append('  ' * (level + 1) + r'\item ' + conv_inline(text))

    # Close remaining levels
    while stack:
        lv, lt = stack.pop()
        result.append('  ' * (lv + 1) + r'\end{' + lt + '}')

    return result


# ─── Block processor ────────────────────────────────────────────────────

class Converter:
    def __init__(self, lines):
        self.lines = [l.rstrip('\n') for l in lines]
        self.idx = 0
        self.out = []
        self.in_frame = False
        self.n = len(self.lines)
        self.section_count = 0
        self._pending_caption = ''

    def emit(self, text='', indent=0):
        if text:
            self.out.append('  ' * indent + text)
        else:
            self.out.append('')

    def close_frame(self):
        if self.in_frame:
            self.emit(r'\end{frame}')
            self.emit()
            self.in_frame = False

    # ── helpers ──────────────────────────────────────────────────────

    def _parse_braces(self, s):
        """Extract key=value pairs and {#label} from a brace group."""
        width = ''
        label = ''
        caption_text = ''
        for m in re.finditer(r'(\w+)=([^\s}\]]+)', s):
            if m.group(1) in ('width', 'w'):
                width = m.group(2)
        m = re.search(r'#([\w:-]+)', s)
        if m:
            label = m.group(1)
        m = re.search(r'caption=([^}\s]+(?:\s+[^}\s]+)*)', s)
        if m:
            caption_text = m.group(1)
        return width, label, caption_text

    # ── top-level dispatch ───────────────────────────────────────────

    def convert(self):
        lines = self.lines

        # ---- parse YAML front matter ----
        meta = {
            'title': '', 'subtitle': '', 'author': '',
            'institute': '', 'date': '', 'aspectratio': '169',
        }
        if lines and lines[0].strip() == '---':
            end = next((i for i, l in enumerate(lines[1:], 1) if l.strip() == '---'), None)
            if end:
                for line in lines[1:end]:
                    m = re.match(r'(\w+):\s*(.+?)\s*$', line)
                    if m:
                        meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
                lines = lines[end+1:]

        # ---- preamble ----
        self.emit(r'% =============================================================================')
        self.emit(r'%  由 md_template/main.md 自动生成')
        self.emit(r'%  编译: xelatex main.tex')
        self.emit(r'% =============================================================================')
        self.emit(r'\documentclass[aspectratio=' + meta['aspectratio'] + r']{beamer}')
        self.emit()
        self.emit(r'% ---- 中文支持 (ctex) ---------------------------------------------------------')
        self.emit(r'\usepackage{ctex}')
        self.emit()
        self.emit(r'% ---- 常用包 -----------------------------------------------------------------')
        self.emit(r'\usepackage{graphicx}')
        self.emit(r'\usepackage{hyperref}')
        self.emit(r'\usepackage{booktabs}')
        self.emit(r'\usepackage{amsmath, amssymb}')
        self.emit()
        self.emit(r'% ---- 样式 -------------------------------------------------------------------')
        self.emit(r'\usepackage{berry}')
        self.emit()
        self.emit(r'% ---- 封面信息 ---------------------------------------------------------------')
        if meta['title']:
            self.emit(r'\title{' + meta['title'] + '}')
        if meta['subtitle']:
            self.emit(r'\subtitle{' + meta['subtitle'] + '}')
        if meta['author']:
            self.emit(r'\author{' + meta['author'] + '}')
        if meta['institute']:
            self.emit(r'\institute{' + meta['institute'] + '}')
        if meta['date']:
            self.emit(f'\\date{{\\{meta["date"]}}}')
        self.emit()
        self.emit(r'\begin{document}')
        self.emit()

        # ---- body ----
        self.lines = lines
        self.idx = 0
        while self.idx < len(self.lines):
            line = self.lines[self.idx]
            stripped = line.strip()

            # Empty line
            if not stripped:
                self.idx += 1
                continue

            # Code block
            if stripped.startswith('```'):
                self._handle_code_block()
                continue

            # Display math $$...$$
            if stripped == '$$' or stripped.startswith('$$') and stripped != '$$':
                self._handle_display_math()
                continue

            # Special directives (must come before general @ div handler)
            if stripped == '@titlepage':
                self.close_frame()
                self.emit(r'\begin{frame}')
                self.emit(r'  \titlepage')
                self.emit(r'\end{frame}')
                self.emit()
                self.idx += 1
                continue

            if stripped == '@toc':
                if self.in_frame:
                    self.emit(r'  \tableofcontents')
                else:
                    self.emit(r'\begin{frame}{目录}')
                    self.emit(r'  \tableofcontents')
                    self.emit(r'\end{frame}')
                    self.emit()
                self.idx += 1
                continue

            # Div (@)
            if stripped.startswith('@') and not stripped.startswith('@@'):
                self._handle_div()
                continue
                self.close_frame()
                self.emit(r'\begin{frame}')
                self.emit(r'  \titlepage')
                self.emit(r'\end{frame}')
                self.emit()
                self.idx += 1
                continue

            if stripped == '@toc':
                if self.in_frame:
                    self.emit(r'  \tableofcontents')
                else:
                    self.emit(r'\begin{frame}{目录}')
                    self.emit(r'  \tableofcontents')
                    self.emit(r'\end{frame}')
                    self.emit()
                self.idx += 1
                continue

            # Section heading
            if stripped.startswith('# ') and not stripped.startswith('## '):
                self.close_frame()
                title = stripped[2:]
                self.emit(r'\section{' + title + '}')
                self.emit()
                self.idx += 1
                continue

            # Frame heading
            if stripped.startswith('## '):
                self.close_frame()
                self._open_frame(stripped[3:])
                self.idx += 1
                continue

            # Pending caption for next table
            if stripped.startswith(':') and not stripped.startswith('@'):
                # Check if next non-blank line is a pipe table
                j = self.idx + 1
                while j < len(self.lines) and not self.lines[j].strip():
                    j += 1
                if j < len(self.lines) and '|' in self.lines[j]:
                    self._pending_caption = stripped[1:].strip()
                    self.idx += 1
                    continue

            # Table (pipe table)
            if '|' in stripped and self.idx + 1 < len(self.lines):
                nxt = self.lines[self.idx + 1].strip()
                if nxt.startswith('|---') or nxt.startswith('|--'):
                    self._handle_table()
                    continue

            # Image
            if re.match(r'!\[.*\]\(.*\)', stripped):
                self._handle_image(line)
                self.idx += 1
                continue

            # List
            if has_list_prefix(stripped):
                self._handle_list()
                continue

            # Paragraph text (or raw LaTeX)
            if self.in_frame:
                self.emit(conv_inline(line))

            self.idx += 1

        self.close_frame()
        self.emit(r'\end{document}')
        self.emit()
        return '\n'.join(self.out)

    # ── frame opener ─────────────────────────────────────────────────

    def _open_frame(self, title):
        """Parse '## [opts] Title {#label}' and emit \begin{frame}."""
        opts = ''
        label = ''
        m = re.match(r'\[([^\]]+)\]\s*(.*)', title)
        if m:
            opts = m.group(1)
            title = m.group(2)
        m = re.search(r'\s*\{#([\w:-]+)\}\s*$', title)
        if m:
            label = m.group(1)
            title = title[:m.start()].strip()

        opt_str = f'[{opts}]' if opts else ''
        self.emit(r'\begin{frame}' + opt_str + '{' + title + '}')
        if label:
            self.emit(r'\label{' + label + '}')
        self.in_frame = True

    # ── code block ───────────────────────────────────────────────────

    def _handle_code_block(self):
        line = self.lines[self.idx]
        info = line.strip()[3:].strip()
        self.idx += 1
        code = []
        while self.idx < len(self.lines) and not self.lines[self.idx].strip().startswith('```'):
            code.append(self.lines[self.idx])
            self.idx += 1
        if self.idx < len(self.lines):
            self.idx += 1  # skip closing ```

        if not self.in_frame:
            return

        # Parse options like {caption=...} from info string
        opts = ''
        cm = re.search(r'\{caption=([^}]+)\}', info)
        if cm:
            opts = f'[caption={cm.group(1)}]'
        self.emit(r'\begin{lstlisting}' + opts)
        for c in code:
            self.emit(c)
        self.emit(r'\end{lstlisting}')

    # ── display math ─────────────────────────────────────────────────

    def _handle_display_math(self):
        line = self.lines[self.idx]
        stripped = line.strip()

        # Single line $$...$$
        if stripped != '$$' and stripped.startswith('$$') and stripped.endswith('$$') and len(stripped) > 2:
            math_content = stripped[2:-2].strip()
            self.idx += 1
            self._emit_math(math_content, '')
            return

        # Multi-line $$ ... $$  (closing may have {#label})
        self.idx += 1  # skip opening $$
        math_lines = []
        label = ''
        while self.idx < len(self.lines):
            l = self.lines[self.idx]
            ls = l.strip()
            if ls.startswith('$$'):
                rest = ls[2:].strip()
                lm = re.search(r'\{#([\w:-]+)\}', rest)
                if lm:
                    label = lm.group(1)
                self.idx += 1
                break
            math_lines.append(l)
            self.idx += 1

        math_content = '\n'.join(math_lines)
        self._emit_math(math_content, label)

    def _emit_math(self, content, label=''):
        if not self.in_frame:
            return
        content = content.strip()
        is_align = content.startswith(r'\begin{align')
        if is_align:
            self.emit(content)
        elif label:
            self.emit(r'\begin{equation}')
            self.emit(content)
            self.emit(r'\label{' + label + '}')
            self.emit(r'\end{equation}')
        else:
            self.emit(r'\[')
            self.emit(content)
            self.emit(r'\]')

    # ── divs (@) ─────────────────────────────────────────────────────

    def _handle_div(self):
        """Handle a line starting with @ — open, close, or column directive."""
        line = self.lines[self.idx]
        stripped = line.strip()

        # Closing @
        if stripped == '@':
            if hasattr(self, '_div_stack') and self._div_stack:
                dt = self._div_stack.pop()
                if dt == 'columns':
                    self.emit(r'\end{columns}')
                elif dt == 'center':
                    self.emit(r'\end{center}')
                elif dt in ('blk', 'alertblk', 'exampleblk'):
                    # Convert blk → block for LaTeX
                    latex_name = dt.replace('blk', 'block')
                    self.emit(r'\end{' + latex_name + '}')
                # column has no \end{} pair
            self.idx += 1
            return

        div_info = stripped[1:].strip()
        parts = div_info.split(None, 1)
        div_type = parts[0].lower()
        div_args = parts[1] if len(parts) > 1 else ''

        if not hasattr(self, '_div_stack'):
            self._div_stack = []

        if div_type == 'cols':
            m = re.search(r'\[([^\]]+)\]', div_args)
            col_opt = m.group(1) if m else 'T'
            self.emit(r'\begin{columns}[' + col_opt + ']')
            self._div_stack.append('columns')
            self.idx += 1
            return

        if div_type == 'col':
            # Strip optional surrounding braces
            cw = div_args.strip('{}')
            if cw and re.match(r'^[\d.]+$', cw):
                cw += r'\textwidth'
            self.emit(r'\column{' + cw + '}')
            self.idx += 1
            return

        if div_type in ('blk', 'alertblk', 'exampleblk'):
            latex_name = div_type.replace('blk', 'block')
            self.emit(r'\begin{' + latex_name + '}{' + div_args + '}')
            self._div_stack.append(div_type)
            self.idx += 1
            return

        if div_type == 'center':
            self.emit(r'\begin{center}')
            self._div_stack.append('center')
            self.idx += 1
            return

        if div_type == 'bibliography':
            self.idx += 1
            bits = div_args.split()
            style = 'unsrt'
            bibfile = 'refs'
            for p in bits:
                p_clean = p.strip('[]')
                if p_clean in ('unsrt', 'plain', 'alpha', 'abbrv'):
                    style = p_clean
                else:
                    bibfile = p_clean
            self.close_frame()
            self.emit(r'\begin{frame}{参考文献}')
            self.emit(r'\bibliographystyle{' + style + '}')
            self.emit(r'\bibliography{' + bibfile + '}')
            self.emit(r'\end{frame}')
            self.emit()
            return

        # Unknown — treat as raw, push nothing
        self.idx += 1

    # ── tables ───────────────────────────────────────────────────────

    def _handle_table(self):
        """Parse a pipe table into tabular."""
        caption = self._pending_caption
        self._pending_caption = ''
        label = ''
        lm = re.search(r'\{#([\w:-]+)\}', caption) if caption else None
        if lm:
            label = lm.group(1)
            caption = caption[:lm.start()].strip()

        # Read header
        header = self.lines[self.idx]
        self.idx += 1
        # Separator
        sep = self.lines[self.idx]
        # Count columns
        col_count = header.count('|') - 1
        self.idx += 1

        # Read data rows
        rows = []
        while self.idx < len(self.lines) and '|' in self.lines[self.idx]:
            rows.append(self.lines[self.idx])
            self.idx += 1

        if not self.in_frame:
            return

        self.emit(r'\begin{table}[htbp]')
        self.emit(r'\centering', indent=1)
        if caption:
            self.emit(r'\caption{' + caption + '}', indent=1)
        if label:
            self.emit(r'\label{' + label + '}', indent=1)

        # Determine alignment from separator line
        align = []
        cells = sep.split('|')[1:-1]
        for c in cells:
            c = c.strip()
            if c.startswith(':') and c.endswith(':'):
                align.append('c')
            elif c.endswith(':'):
                align.append('r')
            elif c.startswith(':'):
                align.append('l')
            else:
                align.append('l')
        # If can't determine, default all to l
        if len(align) != col_count:
            align = ['l'] * col_count

        align_str = ''.join(align)
        self.emit(r'\begin{tabular}{' + align_str + '}', indent=1)
        self.emit(r'\toprule', indent=2)

        # Header row
        hcells = [c.strip() for c in header.split('|')[1:-1]]
        self.emit('  ' * 2 + ' & '.join(hcells) + r' \\')

        self.emit(r'\midrule', indent=2)
        for row in rows:
            cells = [c.strip() for c in row.split('|')[1:-1]]
            self.emit('  ' * 2 + ' & '.join(cells) + r' \\')

        self.emit(r'\bottomrule', indent=2)
        self.emit(r'\end{tabular}', indent=1)
        self.emit(r'\end{table}')

    # ── image ────────────────────────────────────────────────────────

    def _handle_image(self, line):
        m = re.match(r'!\[([^\]]*)\]\(([^\)]+)\)(?:\{([^}]*)\})?', line.strip())
        if not m:
            return
        caption = m.group(1)
        path = m.group(2)
        opts_str = m.group(3) or ''
        width, label, _ = self._parse_braces(opts_str)

        self.emit(r'\begin{figure}[htbp]')
        self.emit(r'\centering', indent=1)
        # Auto-append \textwidth if width is a plain number
        if width and re.match(r'^[\d.]+$', width):
            width += r'\textwidth'
        w_opt = f'[width={width}]' if width else r'[width=\textwidth]'
        self.emit(r'\includegraphics' + w_opt + '{' + path + '}', indent=1)
        if caption:
            self.emit(r'\caption{' + caption + '}', indent=1)
        if label:
            self.emit(r'\label{' + label + '}', indent=1)
        self.emit(r'\end{figure}')

    # ── list ─────────────────────────────────────────────────────────

    def _handle_list(self):
        lines = []
        # Collect consecutive list lines
        while self.idx < len(self.lines) and has_list_prefix(self.lines[self.idx]):
            lines.append(self.lines[self.idx])
            self.idx += 1
        # Also include blank lines followed by more list items
        while (self.idx < len(self.lines)
               and not self.lines[self.idx].strip()
               and self.idx + 1 < len(self.lines)
               and has_list_prefix(self.lines[self.idx + 1])):
            self.idx += 1  # skip blank
            while self.idx < len(self.lines) and has_list_prefix(self.lines[self.idx]):
                lines.append(self.lines[self.idx])
                self.idx += 1

        if not lines:
            return

        latex_lines = process_list_group(lines)
        for ll in latex_lines:
            self.emit(ll)


# ─── CLI ────────────────────────────────────────────────────────────────

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Convert Beamer markdown to LaTeX')
    parser.add_argument('--md', default='md_template/main.md',
                        help='input markdown file (default: md_template/main.md)')
    parser.add_argument('--tex', default='tex_template/main.tex',
                        help='output tex file (default: tex_template/main.tex)')
    parser.add_argument('--check', action='store_true', help='verify roundtrip')
    args = parser.parse_args()

    base = Path(__file__).parent
    md_path = base / args.md
    tex_path = base / args.tex

    if not md_path.exists():
        print(f'Error: {md_path} not found', file=sys.stderr)
        sys.exit(1)

    md_text = md_path.read_text(encoding='utf-8')
    converter = Converter(md_text.splitlines())
    tex_output = converter.convert()

    tex_path.parent.mkdir(parents=True, exist_ok=True)
    tex_path.write_text(tex_output, encoding='utf-8')
    print(f'Converted: {md_path} → {tex_path}')

    if args.check:
        converter2 = Converter(tex_output.splitlines())
        print('Check mode: roundtrip not implemented (TeX → MD would be needed)')


if __name__ == '__main__':
    main()
