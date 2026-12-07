# 项目认知层（AOCI）

## 它是什么

AOCI-CODE 是一套**项目配套文件**，给接手的 AI 编程工具建立「仓库全局认知索引」：
每个受管文件一条 FRAS —— 职责 F、改它时要连带看谁 R、对外契约 A、
以及光看代码推不出、删了就会改错的硬约束 S。靠源码 SHA-256 Baseline 检测
「代码变了索引没跟」。

**它不进 APK、不参与编译、不是源码，但由 Git 管着，反过来管着源码。**
`apk/**`、`docs/feed.*`、`docs/subscribe.*`、`CHANGELOG.md` 这些 CI 自动产物明确排除。

## 仓库里有什么

| 文件 | 作用 |
|---|---|
| `aoci.txt` / `aoci.meta.txt` / `aoci.code.txt` | 认知卷：目录段 + 每个受管文件的 FRAS |
| `AGENTS.md` | 官方托管区块 + 本项目红线（机器契约，别整篇重写） |
| `.aoci/baseline.json` / `config` / `curation` | 哈希基线、配置、策展 |
| `tools/aoci_cognition.py` | 生成认知卷 |
| `tools/aoci_sync.py` | 检测 / 刷新漂移 |
| `verify_aoci.py` | 门禁断言，挂在 `verify_all.py` 与 CI 构建前一步 |

## 改代码的收尾动作

```bash
python3 tools/aoci_cognition.py          # 重新生成
python3 tools/aoci_sync.py --refresh     # 重建 Baseline
python3 verify_all.py                   # 10 套三轮
```

实测：给任一受管 Java 文件加一个空行，`--check` 立刻报漂移并挡住；恢复即对齐。
在装有官方 CLI 的机器上用 `aoci --repo . init --agent <host>` 接管；
**已有索引的仓库禁止再跑 `scan`**，官方会拒绝覆盖 Baseline。

## 写在 S 字段里的红线

这些是一路踩过的坑，接手的人一上来就该看到：

- 放大态球心恒等触点，别再测坐标系原点差
- 不透明度 100% 必须真不透明；两个悬浮球彼此独立
- 抓字骨架只做减法，不加 OCR / 截图兜底
- 控件不许被压行高裁掉；设置页开关一律走 `makeSwitch()`
- 诊断日志在第四选项卡，只记状态与字数，不记正文
- 订阅源不许覆盖成单条目，每条只能有一个 APK 附件
- 朗读页无「调节」组、更多页无「设置」标题与状态卡
- 零 `INTERNET` 权限、固定签名、预览图代码自绘
- 对外页面按 [站点契约](SITE.md) 的九段骨架，不许自创章节

## 状态说明

沙盒里下不到官方二进制（Release 下载域受限、无 Go 工具链），
所以**没有跑过官方 `init` / `scan`**。资产按官方 `cognition-volumes/v1` +
`object-fras/v2` 契约写、Baseline 按原始字节生成。绿色只证明结构与哈希对齐，
F/R/A/S 语义仍需对照源码人工审。
