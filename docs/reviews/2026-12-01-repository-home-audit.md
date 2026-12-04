# math-posts 仓库与首页审查（2026-12-01）

## 证据边界

本次以 GitHub 主分支的目录树、`content/` 清单、`scripts/build_site.py`、`site/assets/`、已有回归测试与 Pages 发布配置为依据；公网首页在当前审查环境无法直接打开。后续页面呈现的验收依赖 PR 的 Chromium smoke（1440 / 768 / 390 / 360 像素），不能把代码审查称作人工目视截图审查。

基线检查：869 个受版本控制的文件；`content/posts.json` 有 148 条题目记录，142 条标记 published、6 条 draft。六个 `specials/` 专题原本分散复制、插入首页，覆盖 52 篇独立专题文章。站点生成产物 `_site/` 不受 Git 版本控制。

## 已修复的高影响问题

| 级别 | 原有问题 | 此次处理 | 验证方式 |
|---|---|---|---|
| P1 · 首页可用性 | 六个专题分别插入独立 `spotlight-section`，六次重复的标题、边距和单卡网格，使知识领域入口被下推 | 统一为 `#special-series` 单个专题网格，六卡按显式顺序展示 | 生成页仅一个 section、六卡、正确 URL |
| P1 · 内容边界 | 首页将全站统称「从 PDF 原题出发」「每篇题解连接 PDF 来源页码」，不适合独立自编专题 | 区分试卷题解与教学母题及题源范围 | 代码内容检查 |
| P2 · 桌面首页布局 | 四个探索入口在 `>1100px` 时使用三列，会出现孤立第四卡 | 大屏四列，平板两列，窄屏一列 | Chromium 元素位置断言 |
| P2 · 构建维护 | 六套专题分别复制文件、加入 sitemap、插入首页 HTML，新增系列需复制粘贴多处代码 | `content/specials.json` 作为唯一发布清单，`build_specials` 负责公开页面和资源，`render_special_gallery` 负责首页展示 | 章节、资源、入口、sitemap 与清单一致 |
| P2 · 题型覆盖 | 首页三张推荐卡均来自同一建平试卷并集中在空间几何 | 改用导数、解析几何、立体几何三个已发布样例 | 检查三份具体文章的已发布状态 |
| P2 · 回归覆盖 | 既有站点验证为多个专题独立维护，易漏新专题 | 按统一清单逐项对比 HTML 和资源，检查不公开 README/evidence/source/py，并验证新首页 | pytest、validate_site、browser_smoke |

## 发布与文件系统设计

```text
content/
  posts.json               # 试卷题目及 published/draft 状态
  specials.json            # 独立专题的公共页面、顺序与资产目录
  papers.json              # 试卷实体
  taxonomy.json            # 规范检索标签
  knowledge-map.json       # 学科知识图
specials/<slug>/
  index.html               # 公开首页
  NN-lesson.html           # 公开章节（须登记）
  assets/  svg/            # 明确列入清单才公开
  evidence.json  source/   # 只保留在源仓库，绝不复制进 _site
posts/<category>/<slug>/
  index.html  assets/cover.svg  evidence.json
scripts/
  build_site.py            # 生成静态站点及唯一专题网格
  validate_site.py         # 全站链接、公式与专题资源一致性
  browser_smoke.py         # Chromium 真实页面与交互检查
```

若要新增第七个系列，在 `specials/<slug>/` 编写 HTML 和静态资源，将准确的 `pages` 与 `asset_dirs` 添加到 `content/specials.json` 即可；遗漏、重复、越界的文件名都应阻断构建。独立专题不占用 `content/posts.json` 的试卷题号，不与官方参考答案混淆。

## 尚未在本次修改范围内解决的事项

1. **历史数学排版审计**：既有 `docs/math-rendering-remediation.md` 提及若干旧文章的 MathML 迁移；此次只涉及索引结构，不将旧页面视为自动完成数学内容校对。
2. **大型构建器**：单个 `scripts/build_site.py` 仍包含题库索引、知识地图、RSS 与专题复制。未来可按站点模块拆分，但应先建立稳定的产物快照测试，防止迁移造成 URL 或草稿泄漏。
3. **站点设计复核**：CI 的页面宽度、链接和浏览器异常测试不是视觉设计师的截图审查；如需进一步优化字距与折行，建议根据本次 CI 截图证据精修。

## 回归验收要求

- `python -m pytest -q`
- `python scripts/build_site.py`
- `python scripts/validate_site.py`
- `python scripts/browser_smoke.py`
- 确认 PR CI 完成后合并；主分支 Pages 完成部署后再报告已上线

上述命令是验收标准，不代表在此文档写入时已经运行成功；应以对应 GitHub Actions 的实际结果为准。
