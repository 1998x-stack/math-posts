# 第二轮审查：math-posts 专题检索、SEO 与发布元数据（2026-12-01）

## 范围与事实

复核 GitHub `main` 仓库目录树（900 个 Git 文件）、`content/posts.json`（155 条，其中 published 149、draft 6）、专题清单 `content/specials.json`（6 套、52 篇章节；另有 6 个专题入口），以及首页模板、`site/assets/site.js`、GitHub Pages CI。公网 Pages 页面无法通过当前浏览工具直接打开，因此交互验收以 Chromium 自动化测试为准，不冒充人工目视审查。

## 确认并修复

| 优先级 | 发现 | 影响 | 修复与验收 |
|---|---|---|---|
| P1 | 首页索引 `posts.json` 仅收录试卷题解，六个专题的 52 篇章节在搜索中不可发现 | 用户搜「最优常数」时找不到专题详细推导 | 从公开专题清单及真实 HTML `title/description` 生成 `specials-search.json`；首页展示独立的专题匹配结果；浏览器验证导数章节能被检索 |
| P1 | 已抽查的导数、椭圆、代数、数论专题源 HTML 均缺 canonical；也缺统一 Open Graph 预览字段 | 公开 URL 无规范信号，分享预览不统一 | 仅在构建产物的 head 注入 canonical/og/twitter 元数据；保持正文不变；逐页验证规范 URL 与 sitemap 路径一致 |
| P2 | 首页搜索的请求失败后保留被拒的 `pending` Promise，用户无法重试加载 | 临时断网后题库搜索一直不可用 | 失败后将 `pending` 复位，下次输入或筛选变化可重新请求；保留静态文章列表兜底 |
| P2 | 试卷题型/试卷来源筛选与独立专题课程的分类逻辑不同 | 若直接混入同一数组会出现伪造的考试分类 | 专题搜索仅响应关键词；选择题型或试卷筛选后隐藏专题结果，并显式说明作用范围 |
| P2 | 专题页面 SEO 和首页搜索缺专门的回归检查 | 新专题上线易出现搜索遗漏或 canonical 异常 | 增加逐页元数据与 58 个公开搜索记录测试，以及 Chromium 桌面/手机搜索行为检查 |

## 数据隔离与不变量

- 不触碰 `posts/**` 原题内容、题源判断或 `status`；六条 draft 继续不得进入公开索引、sitemap、专题匹配。
- `content/specials.json` 是公开专题课程唯一来源；`specials-search.json` 由其中的 `pages` 列表生成，而不是扫描任意文件。
- 专题源文件仅保留一份，构建时补充 `<head>`，不得修改数学证明、MathML、SVG 或交互脚本。
- `posts.json` 的试卷筛选维持原有语义；专题匹配另行显示，不把专题冒充真实考试题。
- 网站审查与仓库发布状态应严格区分：CI/部署成功不等于公网的人工视觉复核。

## 待后续处理

1. `scripts/build_site.py` 仍然较大，可在不改变 URL 的前提下逐步拆出内容索引、知识地图和 RSS 模块，先确保构建产物回归测试充分。
2. 对 `specials-search.json` 可增加更细粒度的知识点标签和汉字别名，而不是只依赖 `title/description`；需避免自动生成错误数学标签。
3. 长期维护应每次检查真实浏览器中的无 JavaScript 降级体验，确认专题入口、静态 SVG 与试卷归档仍可使用。

本报告记载源码审查结论及提交内容，验收结果以对应 GitHub Actions 的实际运行结果为准。
