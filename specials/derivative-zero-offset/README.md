# 双零点偏移：构造函数与对称比较、零点等式隐藏关系

该专题为**四篇独立教学文章**，不是新的考试试卷，不加入 `content/posts.json` 的原卷题号索引。

| 篇目 | 内容 |
|---|---|
| [01-core.html](01-core.html) | 源 PDF 第 6 页第 4 题：恒成立、对称差、对数平均数 |
| [02-product.html](02-product.html) | 变式一：`x exp(-x)=q`，取对数后与母题同构 |
| [03-quadratic.html](03-quadratic.html) | 变式二：`ln x-x²+c`，零点方程出现平方差 |
| [04-convex.html](04-convex.html) | 变式三：`exp(x)-λx-c`，极小值导致反向偏移 |

来源严格区分：母题及题源参考答案来自用户提供的 62 页《导数及其应用大题（解析版）》，其余证明与三道变式来自这次对话生成的 15 页扩展讲义。源 PDF 不公开上传。

每篇用原生 MathML 展示关键公式，提供静态专属 SVG 与无第三方依赖的参数交互。静态回退可读；JS 的滑块交互会改变函数曲线、零点与数值指标。图像不能代替证明。

## 验证
- `python -m pytest tests/test_derivative_zero_offset.py -q`
- `python scripts/build_site.py`
- `python scripts/validate_site.py`
- 浏览器按 1440 / 768 / 390 / 360 px 检查布局、横向溢出、MathML 和滑块；未经实际执行不要声称通过。
