# LaTeX Beamer 模板 — 用 Markdown 写演示文稿

用类似 Markdown 的简洁语法编写 Beamer 幻灯片，通过 `md2beamer.py` 自动转换为 LaTeX 源码。

## 快速开始

```bash
# 1. 编辑内容
vim md_template/main.md

# 2. 转换为 LaTeX
python3 md2beamer.py

# 3. 编译 PDF（需要 TeX Live）
cd tex_template
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```

## 项目结构

```
├── md_template/
│   ├── main.md          ← 源文件（markdown 语法）
│   └── refs.bib         ← 参考文献数据
├── tex_template/
│   ├── main.tex         ← 生成的 LaTeX 文件
│   ├── berry.sty        ← Beamer 样式主题
│   ├── refs.bib         ← 参考文献数据（编译用）
│   └── assets/          ← 图片资源
├── md2beamer.py         ← Markdown → LaTeX 转换器
├── CLAUDE.md            ← AI 辅助开发指南
└── readme.md            ← 本文件
```

## 语法速查

### 文档信息（YAML 前言）

```yaml
---
title: "演示文稿标题"
subtitle: "副标题"
author: "作者"
institute: "所属机构"
date: today          # 自动转为 \today
---
```

### 页面结构

| 语法 | 说明 |
|------|------|
| `<!-- titlepage -->` | 标题页 |
| `<!-- toc -->` | 目录页（放在 `## 目录` 帧内） |
| `# 章节名` | 新章节（自动生成章节标题页） |
| `## 帧标题` | 新幻灯片页面 |
| `## [fragile] 标题` | 带 fragile 选项的帧（用于代码） |
| `## 标题 {#label}` | 带标签的帧（用于跳转） |

### 文字样式

| 语法 | 效果 |
|------|------|
| `**加粗**` | **加粗** |
| `*斜体*` | *斜体* |
| `++下划线++` | 下划线 |
| `==高亮==` | 高亮（alert） |
| `` `代码` `` | 等宽字体（自动转义） |
| `~脚注内容~` | 脚注 |
| `[@citekey]` | 文献引用 |

### 列表

```markdown
- 无序列表项
  1. 嵌套有序列表
  2. 第二项
- 最后一项
```

叠加动画列表：

```markdown
- +-> 逐条出现
- +-> 适合课堂讲解
```

### 数学公式

```markdown
行内公式：$E = mc^2$

行间公式：
$$
\int_{-\infty}^{+\infty} e^{-x^2}\,dx = \sqrt{\pi}
$$ {#eq:gaussian}
```

### 图片

```markdown
![图片说明](assets/1.png){w=0.4 #fig:example}
```

`w=` 后跟数值会自动补上 `\textwidth`。`#` 后为标签。

### 表格

```markdown
: 实验结果对比 {#tab:result}

| 方法 | 准确率 | 召回率 | F1 |
|------|--------|--------|----|
| Baseline | 0.82 | 0.79 | 0.80 |
| Ours     | 0.91 | 0.88 | 0.89 |
```

### 代码

````markdown
## [fragile] 插入代码

```python {caption=Hello World}
def greet(name):
    print(f"Hello, {name}!")
```
````

### Block 环境

```markdown
@block 普通 Block
普通说明文字。
@

@alertblock 警告 Block
重要提示或警告信息。
@

@exampleblock 示例 Block
展示示例或正面结果。
@
```

### 双栏排版

```markdown
@columns [T]
@column {0.45}
**左栏**
- 内容

@column {0.45}
**右栏**
- 内容
@
```

列宽写数值（如 `0.45`）会自动补 `\textwidth`。

### 跳转按钮

```markdown
[按钮文字](#label){.button}
```

### 参考文献

```markdown
@bibliography [unsrt] [refs]
@
```

默认为 unsrt 风格，可指定其他 bibstyle 和 bib 文件名。

### 居中

```markdown
@center
居中内容
@
```

### 原始 LaTeX

所有不以 Markdown 语法开头的内容会原样输出，可直接嵌入 LaTeX 命令。

## 自定义路径

```bash
python3 md2beamer.py --md my/file.md --tex output/main.tex
```

## 样式定制

编辑 `tex_template/berry.sty` 可修改主题、配色、代码高亮、页脚等。

## 依赖

- **编译 LaTeX**: TeX Live（xelatex）、ctex 包、Noto Sans CJK SC 字体
- **转换脚本**: Python 3（标准库，无需额外安装）
