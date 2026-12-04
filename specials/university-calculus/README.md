# 大学微积分十二讲

十二讲八环节数学教学专题；课程索引 `index.html`，每篇八幅带语义说明的 SVG，公式以原生 MathML 输出。

- 页面：`01-limits-continuity.html` 至 `12-multiple-integrals.html`，文件名见 `source/chapters.json`。
- 发布入口：`content/specials.json`；构建脚本 `scripts/build_site.py`，无需修改生成目录 `_site/`。
- 数据源：`source/chapters.json`，整理自用户与助手的大学微积分十二讲讨论，非试卷题源。
- 维护约束：保持数学条件、图注、公式一致。完整的原始长篇讲义仍可作为进一步扩写的参考；本系列是便于线上阅读的精选讲义。
- 验证：`python -m pytest -q tests/test_university_calculus.py`；另需仓库完整 CI、浏览器响应式及 Pages 实际上线确认。
