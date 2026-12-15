# 站点契约 · 对外页面怎么组织

> 这份文档是 **本次重做后所有对外页面的唯一基准**。它不继承任何一版旧页面的章节：旧的
> 「30 秒看懂 / 为什么 GitHub 上找不到第二个 / 版本流水账章节 / 三个真实场景」
> 整条叙事线已废弃。重写依据是公开可查的优秀开源项目做法，不是把旧稿修一修。

## 一、依据

| 做法 | 来源 | 我们怎么用 |
|---|---|---|
| README is a landing page, not documentation | GitHub README 结构指南、Blackwell Systems | README 控制在约 120 行，只回答「是什么 / 值不值得 / 怎么开始 / 去哪深挖」 |
| 3 秒 → 30 秒 → 60 秒 → 深水区 | GitHub README Structure | 首屏判定、三步上手、能力清单、文档链接矩阵，逐层下沉 |
| 一个主 CTA，首屏无竞争 CTA | 落地页区块拆解 | 全站只有「下载安装包」是按钮，同一个 offer 最多出现三处（首屏 / 下载区 / 结尾）；订阅、文档、GitHub 都是次级文字链接 |
| 事实徽章 3–8 个，不堆装饰 | GitHub Hero 首屏模式 | 用纯文本事实行（版本 / 许可 / 平台 / CI / 权限），**不加载外部徽章图片** |
| Link, don't duplicate | README Best Practices 2025 | 安装细节只在落地页，架构只在开发者文档，历史只在 CHANGELOG；README 只给链接 |
| 诚实边界换取信任 | 开源推广指南 | 「不做什么」放在能力之后、下载之前，不藏进 FAQ 末尾 |
| 数字弹药库要活数据 | 高转化 README 自查表 | 历史版本数、自检套数、受管文件数由仓库实时计算，门禁逐项核对 |
| 按受众拆文档 | Immich 仓库结构 | 使用者 / 关心隐私者 / 贡献者 / 维护者，四条互不重叠的路径 |
| Quickstart 三步、每步写预期结果 | README Checklist | 装包 → 开无障碍 → 记住三句话，每步都写「你会看到什么」 |

## 二、三层受众与页面清单

| 层 | 读者 | 页面 | 唯一职责 |
|---|---|---|---|
| L1 | 第一次进来的人 | `README.md` `README.en.md` `docs/index.html` `promo/下载页.html` | 3 秒判断要不要用，60 秒内装上 |
| L1 | 长辈 / 帮忙装的人 | `使用说明.md` | 一步一图一句话，不出现技术词 |
| L2 | 在意数据的人 | `docs/privacy.md` `SECURITY.md` | 说清读到什么、不记什么、系统层面为什么传不出去、漏洞怎么报 |
| L3 | 想改代码的人 | `CONTRIBUTING.md` `CODE_OF_CONDUCT.md` `docs/开发者.md` `docs/aoci.md` | 怎么跑自检、哪些红线不能碰、认知层怎么维护 |
| L3 | 维护者 | `docs/SITE.md` `docs/design.md` `docs/app-ui.md` `docs/推广素材.md` `docs/repo-meta.json` `CHANGELOG.md` `.github/ISSUE_TEMPLATE/bug_report.md` `.github/ISSUE_TEMPLATE/feature_request.md` `.github/ISSUE_TEMPLATE/config.yml` `.github/PULL_REQUEST_TEMPLATE.md` | 设计依据、发版物料、历史、反馈入口 |

`AGENTS.md` 与 `aoci.*.txt` 是机器契约，不属于展示页面，重写会破坏认知层，只同步红线。
`docs/feed.*` / `docs/subscribe.*` 由 `tools/make_feed.py` 在 CI 生成，属于分发资产。

## 三、统一骨架（九段，L1 页面必须按这个顺序）

1. **Identity** — 项目名 + 一句可验证的价值主张（为谁、解决什么、产出什么）+ 事实行
2. **Evidence** — 产品示意（内联 SVG / 仓库内真实预览图）+ 活数据条
3. **Quickstart** — 三步，每步带预期结果
4. **Capabilities** — 三个动作，按「动作 / 怎么做 / 得到什么」写，不按源码模块罗列
5. **Boundaries** — 不做什么、已知限制、不适合谁（诚实优先）
6. **Trust** — 一句话隐私结论 + 链接
7. **Download** — 唯一主 CTA；订阅与直链分开说清，折叠技术细节
8. **Docs** — 按受众的链接矩阵，不复制正文
9. **Community & License** — 反馈入口、MIT

## 四、单一真源（口径写死，全站不许各写各的）

| 项 | 唯一写法 |
|---|---|
| 产品 | 看得清 / KanDeQing |
| 一句话 | 给看小字费劲的人做的 Android 辅助工具，用两个悬浮球把屏幕上的字放大或念出来 |
| 三个动作 | 按住白球放大 · 点一下念屏幕上的字 · 复制完点绿球念 |
| 球 | 两个**独立**悬浮球；右下角红绿球是唯一总开关 |
| 开关 | 「复制朗读」默认开、「复制后自动朗读」默认关，都在「朗读」页 |
| 隐私 | 根本没有申请 `INTERNET` 权限，不是承诺不上传，是系统层面没有这个能力 |
| 取字 | 只走 Android 官方无障碍树，不用 OCR、不截图 |
| 版本 | 从 `app/build.gradle` 读；页面不写死会过期的数字 |
| 下载 | 一条固定直链，永远指向最新版 |
| 订阅 | 一份 feed，列出全部历史版本，每条**只有一个 APK 附件** |
| 边界 | 读不到图片里的字；没上架应用商店；Android 10+ 后台读剪贴板受限，自动读是尽力而为；固定签名覆盖安装 |
| 诊断日志 | 在「更多」页，只记手势、状态、错误和字数，不记正文 |

## 五、设计系统

- 底色 `#F7F9FC`，卡片纯白，唯一强调色 `#2F5BEA`，文字 `#12161C / #475161 / #6B7686`
- 字号刻度 `12 / 14 / 16 / 20 / 28 / 40 / 56`，间距只用 `8` 的倍数
- **零外部资源**：不引字体、不引 CDN CSS、不加载 JS、不加载外链图片；产品示意内联 SVG
- 可访问性：跳过导航、可见焦点、`prefers-color-scheme` / `prefers-reduced-motion` / `prefers-contrast`、语义标签、所有图有替代文本
- 给低视力人群做的工具，页面自己得先能读：正文对比度 ≥ 7:1，正文字号不小于 16px

## 六、权限引导口径

- 第一次打开会索取「显示在其他应用上层」权限，**可拒绝、不强制**，拒绝后不影响其他功能。
  这个权限的用途只写一个：显示引导面板，不读屏幕内容、不联网。
- **系统设置页会隐藏第三方浮层**：Android 12 起 `HIDE_OVERLAY_WINDOWS` /
  `SYSTEM_FLAG_HIDE_NON_SYSTEM_OVERLAY_WINDOWS`（`hideNonSystemOverlayWindows`）会在
  设置页与无障碍警告弹窗上隐藏非系统 overlay，是防诱导的安全设计。页面必须如实写，
  **禁止承诺「设置页上一定有浮窗」**。
- 因此引导分两层：服务已在跑 → 用 `TYPE_ACCESSIBILITY_OVERLAY` 可信层，能盖系统设置页；
  首次开启服务没跑 → 应用内**带箭头的分步引导**兜底，参考 GKD 的 HyperOS 完整授权流程。
- 分步引导按品牌给步骤与箭头：HyperOS/MIUI、EMUI/MagicOS、ColorOS、OriginOS/FuntouchOS、
  One UI、Flyme、原生/其他，各有 `overlayPath` / `accessibilityPath` / `extraHint` 与 `steps()`；
  每步一个直达按钮，返回自动推进，开好自动收起；引导层只在引导流程中存在，不跨应用常驻。
- **必须讲清「不能替你点开关」**：两个权限都要求本人在系统页确认，产品只负责讲清入口并送过去。
- 面板不抢焦点、不拦系统弹窗（`FLAG_NOT_FOCUSABLE | FLAG_NOT_TOUCH_MODAL`）；
  小米的「受限制的设置」是第 1 步，按钮直接跳那一页。
- 厂商设置页的分级跳转参考 XXPermissions，按本工程构建方式落地，不引入运行时依赖；
  文档里不再把语言选型或依赖数量写成架构原则或卖点。

## 七、维护规则

- 发新版只改 `app/build.gradle` 的版本号 + `docs/repo-meta.json`；`verify_pages.py` 会点名没跟上的页面
- 新增对外页面必须先在这份契约的清单里登记，否则门禁不认
- 任何页面不得再出现版本流水账、对比表式营销段、并排多个主按钮、外部资源引用
- 门禁做反向注入验证：故意把某页改回旧写法，必须被拦下
