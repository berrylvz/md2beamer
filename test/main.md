---
title: "最简单的 Beamer 模板"
subtitle: '基于 \LaTeX{} 的演示文稿'
author: "作者姓名"
institute: "所属机构"
date: today
---

<!-- titlepage -->

## 目录

<!-- toc -->

# 字体效果

## 字体效果

这是一段普通文本。

- **加粗** —— 使用 `\textbf{}`
- *斜体* —— 使用 `\textit{}`
- ++下划线++ —— 使用 `\underline{}`
- ==高亮== —— 使用 `\alert{}`
- `\texttt{}` —— 使用 `\texttt{}`
- {\tiny 极小} {\small 小} {\large 大} {\huge 巨大}

这是一个脚注的例子~这是脚注内容，位于页面底部~。

LaTeX 的基础知识可参考 [@lamport]，Beamer 用法详见 [@tantau]。

# 列表环境

## 无序列表

- 苹果
- 香蕉
- 樱桃
  - 子项——甜樱桃
  - 子项——酸樱桃

## 有序列表

1. 第一步：打开编辑器
2. 第二步：编写代码
3. 第三步：编译运行
   1. 检查语法错误
   2. 查看输出结果

# 动画

## 列表叠加效果 {#sec:animation}

- +-> 逐条出现
- +-> 适合课堂讲解
- +-> 吸引观众注意力

# 公式、图片、表格、代码

## 数学公式

行内公式：$E = mc^2$

行间公式：

$$
\int_{-\infty}^{+\infty} e^{-x^2}\,dx = \sqrt{\pi}
$$ {#eq:gaussian}

多行公式：

$$
\begin{align}
(a + b)^2 &= a^2 + 2ab + b^2 \label{eq:square} \\
(a - b)^2 &= a^2 - 2ab + b^2 \notag
\end{align}
$$

## 插入图片

![示例图片，存放在 assets/ 目录下](assets/1.png){w=0.4 #fig:example}

## 插入表格

: 实验结果对比 {#tab:result}

| 方法 | 准确率 | 召回率 | F1 |
|------|--------|--------|----|
| Baseline | 0.82 | 0.79 | 0.80 |
| Ours     | 0.91 | 0.88 | 0.89 |

## [fragile] 插入代码

```python {caption=Hello World}
def greet(name):
    """打印问候语"""
    print(f"Hello, {name}!")

greet("Beamer")
```

## Block 环境

@block 普通 Block
用于一般性说明文字。
@

@alertblock 警告 Block
用于重要提示或警告信息。
@

@exampleblock 示例 Block
用于展示示例或正面结果。
@

# 双栏排版

## 双栏排版 {#sec:columns}

@columns [T]
@column {0.45}
**左栏**
- 第一项
- 第二项
- 第三项

@column {0.45}
**右栏**
这里可以放图片：
![](assets/1.png){w=}
@

## 双栏公式与文字

@columns [T]
@column {0.45}
**文字描述**
- 左侧解释公式含义
- 右侧展示公式

@column {0.45}
**数学公式**
$$
f(x) = \int_{0}^{\infty} \frac{\sin x}{x}\,dx
$$
@

@bibliography [unsrt] [refs]
@

## 致谢

@center
\vfill
{\Huge 谢谢！}\\[1em]

{\Large 欢迎提问}\\[2em]

\small
幻灯片源码：\url{https://example.com}
\vfill
@
