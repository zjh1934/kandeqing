<div align="center">

# 看得清

**两个独立的小球，各管各的：按住放大、点字朗读、点绿球读剪贴板。**

**不联网 · 不上传 · 不用 OCR · 不学手势 · 两个球 · 免费开源**

[![版本](https://img.shields.io/badge/version-3.9.29-2F6BFF)](https://github.com/zjh1934/kandeqing/releases/latest)
[![Android](https://img.shields.io/badge/Android-7.0%2B-3DDC84)](https://github.com/zjh1934/kandeqing)
[![网络权限](https://img.shields.io/badge/no%20internet%20permission-0-critical)](https://github.com/zjh1934/kandeqing/blob/main/app/src/main/AndroidManifest.xml)
[![协议](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![下载](https://img.shields.io/github/downloads/zjh1934/kandeqing/total?color=orange)](https://github.com/zjh1934/kandeqing/releases)

[下载安装包](https://github.com/zjh1934/kandeqing/releases/latest) ·
[给长辈的图文说明](%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E.md) ·
[项目主页](https://zjh1934.github.io/kandeqing/) ·
[English](README.en.md)

</div>

---

## 30 秒看懂

屏幕上是**两个独立的小球**，各管各的、都能单独拖动：

| 球 | 你想干什么 | 怎么做 |
|---|---|---|
| **白球** | 字太小，看不清 | **按住** → 画面放大，手指挪到哪看到哪，松手还原 |
| **白球** | 不想用眼睛了 | **点一下白球** → **点屏幕上那段字** → 从这句开始念 |
| **绿球** | 刚复制了一段话 | **点一下绿喇叭球** → 念剪贴板；朗读中**再点一下**停止 |
| | 复制完就想听 | 「朗读」页打开「复制后自动朗读」（默认关） |

绿球是「复制朗读」开关（默认开）打开后才出现的第二个球，样子照开源项目
[点读 · TapRead](https://github.com/DLWangSan/tapread) 的绿色喇叭做的。
两个球**没有双击、不抢手势**：白球点一下就是点一下，绿球点一下就是读复制内容。

Android 10 起系统不允许后台应用读剪贴板，所以绿球点击时靠无障碍焦点窗口
临时取得读取资格，不截图、不走 OCR、不联网；剪贴板内容只在本地交给语音引擎，
日志不记正文。Android 13 起系统自己会弹「已读取剪贴板」提示，属系统行为。

**3.9.29 五处按反馈清理**：朗读页删「调节」两字，**语速、音调上移到「读多少」下面**，
与语音引擎、音色、试听同在一张卡片；删剪贴板下「复制后点绿球最稳…」长说明；
更多页删「设置」两字，顶部「两个独立小球 / 已连接」整块状态卡也删掉。
`Ui.group` 现在支持无标题卡片。**倍率、触发时长、语速、音调、无障碍校验、复制朗读两个开关
一条没断**，新增 12 项防复活断言逐条钉住。改前 / 改后对照见 [docs/app-ui.md](docs/app-ui.md)。

**3.9.28 删掉没意义的「实时预览」**：放大页顶部那块示例文字 + 蓝圈，拖倍率只缩放一行字，
对调设置没帮助，整块删除；放大页直接从「参数」开始。连带清掉只服务它的 `ZoomPreview` 类、
`Ui.previewRow` 组件与 `Theme.ROW_PREVIEW` 死常量，代码继续做减法。
**倍率、触发时长、行为开关的存值与刷新链路一条没动**。
改前 / 改后对照见 [docs/app-ui.md](docs/app-ui.md)。

**3.9.27 弹层按开源源码重做**：先更正——参照的 FluxDown 是**完全开源**的
（[zerx-lab/FluxDown](https://github.com/zerx-lab/FluxDown)，AGPL-3.0），上一版说它闭源是错的。
这回真读了 `FluxSheet.kt` 与 `AddHostSheet.kt`：底部弹层改回 `detent=Wrap`，
**卡片按内容量高度**（3 个选项就 3 个选项高），删掉写死高度和多余的「取消」；
顶部 24dp 灰色把手连标题行整体**可往下扒收起**，下拉 1:1 跟手、上拖 5 倍阻尼，
松手过 90dp 或快速一甩收起，没到就回弹；遮罩随手指渐隐，底层页面一直看得见。
参数对应源码 `dismissPx=90.dp` / `flingPx=600.dp/s`。20 张代码自绘预览含收起过程图，
见 [docs/app-ui.md](docs/app-ui.md)。**所有开关与回调电路仍逐条核对、一条没断**。

**3.9.26 界面收紧与切页交互**：按「大字没意义、悬浮球和无障碍权限不该每页常驻当尚方宝剑」重排 —— 四个页面删掉 32sp 超大标题，顶部不再挂状态大卡；悬浮球状态、无障碍权限收进**「更多 → 设置」**，更多页重排成「设置 / 关于 / 分享 / 其他」四个模块，状态卡里不再重复摆开关（右下角红绿球仍是唯一开关）。新增**左右滑动切换选项卡**：落在滑块上不抢手势、折叠弹层打开时不切页、竖向滚动优先、到边界不越界；每次切换一次轻震动，受「震动反馈」开关控制；切走再切回保留该页滚动位置。顺手删掉已无调用的 `iconTile/glyphFor/tileLp` 三个方法，代码继续做减法。**所有开关与回调电路逐条核对、一条没断**（`verify_ui` 28 项电路断言）。18 张代码自绘预览含改前/改后、红绿两态、底部弹层与滑动示意，见 [docs/app-ui.md](docs/app-ui.md)。

**3.9.25 设置界面重做**：按你给的那套下载器界面把 App 内 UI 整个对齐了 ——
浅冷灰底 + 纯白大圆角卡片、卡片外灰色分组标题、超大页面标题（朗读 / 放大 / 悬浮球 / 更多）、
主副标题层级、蓝色胶囊按钮、底部悬浮白胶囊导航（选中态浅蓝高亮）。
字号层级拉开（正文 16 / 说明 12 / 标题 32），组距与行高加大，滑块行不再被裁。
**图标只在状态卡留一个**：第一版给每行都塞 40dp 图标方块，还把好几个滑块映成同一个图标，
一屏三四个一模一样的，已全部砍掉；参数行 / 开关行 / 状态行纯文字，动作行是蓝色文字 +
20dp 小线性图标且三个各不相同。
**无障碍权限只占一条行**：左标题 + 灰副标题 + 右侧「✓ 已开启」绿胶囊 /「去开启」蓝胶囊，
删掉了原先占满整行的大蓝按钮。折叠菜单改成**底部弹层**：灰遮罩 + drag handle + 大标题 + X +
选中项浅蓝底蓝色对勾 + 描边「取消」胶囊。
**最关键的是底部结构**：四个选项卡在一条白胶囊里，右下角**红绿球**是独立浮起、
和胶囊不相连的第二个按钮 —— 它就是悬浮球总开关：**绿台白字「开」＝运行中，红台白字「关」＝已关闭**，
点一下切换；更多页顶部状态卡已在 3.9.29 整块删除，不再重复摆开关或连接状态。
**所有业务逻辑一行没动**：开关回调、Prefs、无障碍校验、服务刷新、抓字、放大、球心对齐、
剪贴板链路、TTS、诊断日志全原样。16 张页面预览、改前/改后、红绿两态与底部弹层对照见
[docs/app-ui.md](docs/app-ui.md)。

**3.9.24 设置页开关**：开关不再靠系统 tint 染色 —— 旧版轨道颜色太淡、部分 ROM 上几乎透明，
只剩一个灰/蓝圆点，看不出是开关。现在轨道与圆钮全部代码自绘：关闭态是**明确的灰色胶囊底 +
白色圆钮在左**，开启态是**实心蓝胶囊底 + 白色圆钮在右**，关掉 splitTrack、显式清空 tint，
浅色深色主题都一眼分得清；整行也可点。所有开关的回调电路一行没动。

**3.9.23 配色与不透明度**：旧「清釉」七色低饱和发灰、不醒目，换成高饱和「明朗」
七色（雪白 / 电蓝 / 翠绿 / 琥珀 / 珊瑚 / 亮紫 / 青碧），按球色亮度自动配深或白对比描边，
浅色深色壁纸都一眼能找到；朗读空心环加对比底环，竖线与转圈小点改成球色填充 + 深色描边。
**不透明度调到 100% 现在真的完全不透明**：旧版实心球是径向渐变，中心最多 90%、
边缘一路透明，调满也发虚；现在 0~80% 半径用完整 alpha，只有最外 20% 做短柔边抗锯齿。
安装包文件名统一为 `kandeqing-v<版本>.apk`，订阅里每条都分得清。改前 / 候选 / 改后
对比图见 Release 说明与 Pages。

**「复制后自动朗读」在 Android 10+ 上不保证每次都触发** —— 官方只允许默认
输入法或当前有输入焦点的应用读剪贴板，无障碍服务不是豁免。点读也是把
「复制后点球」当默认用法，自动读只是可选项。没自动念时，点一下绿球即可。

球会用自己的样子告诉你它在干什么：

```mermaid
flowchart LR
    A["空心环<br/>待命"] -->|点一下| B["实心球<br/>准备选字"]
    B -->|点屏幕上的字| C["环 + 两竖<br/>朗读中"]
    C -->|再点一下| A
    A -->|按住| D["放大跟手"]
    D -->|松手| A
    G["绿喇叭球<br/>复制朗读"] -->|点一下| E["念剪贴板"]
    E -->|朗读中再点| G
    style G fill:#00B578,stroke:#FFFFFF,color:#FFFFFF
    style E fill:#121212,stroke:#00B578,color:#FFFFFF
    style A fill:#121212,stroke:#FFFFFF,color:#FFFFFF
    style B fill:#2F6BFF,stroke:#2F6BFF,color:#FFFFFF
    style C fill:#121212,stroke:#FFFFFF,color:#FFFFFF
    style D fill:#262626,stroke:#FFFFFF,color:#FFFFFF
```

---

## 为什么 GitHub 上找不到第二个

把「**实时放大**」和「**点哪读哪**」做进同一个悬浮球、同一套手势、同一个无障碍服务里的，我们目前没有找到同类开源项目。常见的方案各自只解决一半：

| 方案 | 放大 | 点哪读哪 | 读屏 / 朗读 | 要学手势 | 要联网 / OCR |
|---|:---:|:---:|:---:|:---:|:---:|
| 系统三击放大 / 放大镜 App | ✅ | ❌ | ❌ | 部分 | 否 |
| Select to Speak / TalkBack | ❌ | 部分 | ✅ | **要学** | 否 |
| OCR 选区朗读类 | ❌ | ✅ | ✅ | 要框选 | **要截图 + OCR** |
| 剪贴板朗读类 | ❌ | ❌（要先复制） | ✅ | 否 | 否 |
| **看得清** | **✅** | **✅** | **✅** | **点 / 按住 / 点绿球** | **都不需要** |

**我们的取舍很明确**：屏幕取字只走 Android 官方 `AccessibilityNodeInfo` 树，不截图、不做 OCR、不引入模型；复制朗读走系统 `ClipboardManager` + 无障碍焦点窗口，同样零网络、零截图。
第三方「剪贴板朗读」类 App 只做这一半，我们把**复制完点绿球朗读**（以及可选的复制后自动朗读）一起集成进了同一套无障碍服务里，不用再装第二个 App、不用学第二套手势。
换来的是**点一下就出声、零网络权限、屏幕内容一步都不出手机**；代价是图片里的字、游戏/Canvas 自绘的字读不到。
这不是缺陷没修完，是刻意选的路 —— 需要读图片里的字，OCR 类工具更合适。

> 面向的是**还看得见、但看得很吃力**的人：老花、低视力、弱视、术后恢复、看一会儿就眼酸。
> 完全看不见的朋友，系统自带的 TalkBack 更合适。

---

## 装上就能用

**👉 [下载最新版 APK](https://github.com/zjh1934/kandeqing/releases/latest)**（在 Assets 里点 `kandeqing-v3.9.29.apk`）

1. 点开下载好的文件 → 提示「未知来源」时选 **允许 / 继续**（安卓对所有非商店应用的统一提醒，不是软件有问题）
2. 装完打开 → 按首页提示去 **设置 → 无障碍 → 看得清 → 打开**
3. 屏幕边上出现**两个小球**（白球 + 绿喇叭球），就好了

| 手机 | 无障碍入口 |
|---|---|
| 华为 / 荣耀 | 设置 → 辅助功能 → 无障碍 |
| 小米 / 红米 | 设置 → 更多设置 → 无障碍 |
| OPPO / 一加 / realme | 设置 → 其他设置 → 无障碍 |
| vivo / iQOO | 设置 → 快捷与辅助 → 无障碍 |
| 三星 | 设置 → 辅助功能 → 已安装的应用程序 |
| Pixel / 原生 | 设置 → 系统 → 无障碍 |

> **球过一会儿没了？** 部分国产 ROM 的省电策略会自动关掉无障碍服务，
> 到「电池 / 省电」把「看得清」设成 **不限制** 即可。

完全不懂手机的长辈，请看 **[给长辈的图文说明](%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E.md)**，每一步都配了照着做就行的话。
也可以把 **[下载页](https://zjh1934.github.io/kandeqing/)** 直接发给家人。

**从 3.7 起签名密钥固定，新版可以直接覆盖安装**，不用卸载。

---

## 三个真实场景

**① 微信里孩子发来一大段话**
字号调到最大还是费劲 → 点球 → 点第一句 → 从这句一路念下去。
只想听一句，把「朗读 → 读多少」调成「只读一句」。

**② 药盒说明书、快递单号**
按住球放大，手指挪到「用法用量」那行，看清了松手；数字怕看错，点一下让它念一遍。

**③ 看十几分钟就眼睛酸**
按住 = 放大看，点一下 = 用耳朵听，两种休息方式随手切，不用换 App、不用切设置。

---

## 能调什么

打开 App，底部四个标签页：**声音 / 调节 / 悬浮球 / 更多**。

- **声音**：语音引擎、音色（中文短名）、语速、音调、试听、**读多少**（只读一句 / 读到段末 / 读到屏底）
- **朗读 / 剪贴板**：**双击球读剪贴板**已移除，改成两个开关 ——
  「复制朗读」（默认开，打开才出现绿球）与「复制后自动朗读」（默认关，复制新内容时念出来）
- **调节**：放大倍率 1.5–5.0、按住多久算放大、放大时球是否跟着变大
- **悬浮球**：大小、不透明度（3.9.23 起调到 100% 是真不透明）、闲置淡出、松手贴边、震动反馈、7 种高饱和明朗色
- **更多**：主题跟随系统 / 浅色 / 深色、一键推荐给家人、联系作者、**诊断与日志**（查看 / 复制 / 导出 / 清空，只记状态与字数、不记正文）

每页底部都有「恢复默认」，调乱了点一下就好。

---

## 隐私：从系统层面就传不出去

**这个 App 根本没有申请 `INTERNET` 权限。** 不是「我们承诺不上传」，是 Android 不给它这个能力 ——
可以直接翻 [AndroidManifest.xml](app/src/main/AndroidManifest.xml) 核对。

- 屏幕上读到的字只在内存里活几秒，读完就没了
- 日志只记软件自己的状态（按下了、开始朗读了、抓到多少段），**不记任何读到的文字**
- 没有第三方 SDK、没有统计、没有广告、没有账号体系

详见 **[隐私说明](docs/privacy.md)**。

| 权限 | 用途 |
|---|---|
| 无障碍服务 | 画球、读屏幕文字、控制放大 —— 唯一途径 |
| 震动 | 点中/开始读/读不到时给一下触感，可在「悬浮球」页关 |
| 前台服务 + 通知 | 让系统别随手杀掉，通知可划掉 |

---

## 常见问题

**球没出来？** 确认「设置 → 无障碍」里「看得清」还开着；App 首页那行字会直接告诉你卡在哪一步。

**点了字说「这里没读到文字」？** 会有一记长震明确告诉你没抓到，不是呆在那里。
多数情况是点在行间距/留白上，往字上再点一次即可；游戏、纯图片、自绘界面不向无障碍提供文字，读不到是正常的。

**为什么点一下到出声有等待？** 点字后球里一排小点会转圈，出声才换成两竖线 —— 不会让你猜是不是卡住了。

**放大之后字发毛？** 放大是把屏幕像素拉开，不会重新排版，这是系统放大的固有代价。想又大又清楚，用朗读。

**声音不好听 / 太快？** 「声音」页换引擎和音色、调语速，旁边有「恢复默认」。

**绿球不见了？** 「朗读 → 剪贴板」里的「复制朗读」开关默认开；关掉它绿球就收起，白球照常用。

**复制完没自动念？** 「复制后自动朗读」默认关，要手动打开；Android 10 起系统限制后台读剪贴板，自动读属尽力而为，**点一下绿球最稳**。验证码、过短、纯数字内容会跳过，不会念出来。

**想装旧版本？** 订阅源里是全部历史版本（从球球 2.0 到当前版），逐版一条，下载器里按文件名 `kandeqing-vX.Y.Z.apk` 挑就行。

---

## 已知边界（如实写）

- 读不到**图片里的字**、Canvas 自绘文字、多数游戏界面 —— 只走无障碍树，不做 OCR
- 依赖 App 向无障碍暴露文字；个别 App 不提供节点
- 放大是像素放大，边缘会毛
- 未上架应用商店，升级靠自己下载新版（可直接覆盖安装）
- `targetSdkVersion 29`：为保留 AIDE 构建能力；上架商店需提到 33+ 并补前台服务类型声明

完整清单见 **[已知限制与开发者文档](docs/%E5%BC%80%E5%8F%91%E8%80%85.md)**。

---

## 给开发者

- [架构、抓字链路、放大坐标公式、自检与构建](docs/%E5%BC%80%E5%8F%91%E8%80%85.md)（从 README 搬出来的技术详版）
- [更新记录](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) · [安全与反馈](SECURITY.md)
- 纯 Java，无第三方运行时依赖，`compileSdk 30 / minSdk 24 / targetSdk 29`
- push 到 `main` 会用固定密钥自动出包、回传 `apk/`、发布 Release、重建订阅源
- 仓库带一份随 Git 受管的 [AOCI 认知索引](docs/aoci.md)；改了源码要 `python3 tools/aoci_sync.py --refresh`，
  否则 `verify_all.py` 会挡住提交。对外页面由 `verify_pages.py` 按当前版本逐页校验，防止页面原地踏步

---

## 下载与订阅：两种链接别填混

**两种链接，别填混**：

**① 「新建订阅 / RSS 2.0 · Atom · JSON Feed」框**（订阅源，填下面任一条）：

- **主推（已配好的订阅继续用这条）**：[https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom](https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom) （Atom，实测 `application/atom+xml`；CDN 同名文件有几小时缓存，新版本条目会自动出现，不用改订阅）
- 无缓存备用（立刻看到新条目）：[https://raw.githubusercontent.com/zjh1934/kandeqing/main/docs/feed.atom](https://raw.githubusercontent.com/zjh1934/kandeqing/main/docs/feed.atom) —— raw 返回 `text/plain`，个别下载器若按 Content-Type 严格校验需手动指定 Atom
- [https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.json](https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.json) （JSON Feed，实测 `application/json`）

订阅源里是**全部历史版本**（从球球 2.0 到当前版本，逐版一条），最新在最前，
每条 `enclosure` / `attachments` **直接指向该版本的 APK 文件**，不指向 Release
网页；带版本、大小、SHA256，CI 每次发版追加一条、旧版本不删。想永远只拿最新
就用下面②的固定直链。**不要填** GitHub 自带的 `releases.atom` —— 它的条目链接
是 HTML 网页，下载器会报「server returned HTML page」。

**CDN 缓存**：jsDelivr 对 `@main` 同名文件有几小时缓存，发版后订阅列表可能
晚一点才出现新版本；CI 每次发版会主动清一次缓存。想立刻拿最新，用
**GitHub Pages 备用订阅**（不走 jsDelivr、无缓存）：
`https://zjh1934.github.io/kandeqing/feed.atom`；或直接用下面②的固定直链下最新版。
早期的 `docs/subscribe.atom` / `subscribe.json` 是同一份内容的旧路径，订阅请一律
用上面 `docs/feed.atom` / `feed.json`。

**② 「直接下载 / 新建下载任务」框**（文件直链，不是 feed）：

- **主推**（实测已是 3.9.29、无 CDN 缓存滞后、不重定向、链接永不变）：[https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk](https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk)
- 备用（jsDelivr）：[https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/apk/kandeqing-latest.apk](https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/apk/kandeqing-latest.apk) —— 同名文件在 CDN 边缘可能滞后一版；要最新版就从订阅里选第一条 3.9.23，那条走版本化路径，不受缓存影响
- 备用 B（GitHub Pages 托管）：[https://zjh1934.github.io/kandeqing/kandeqing-latest.apk](https://zjh1934.github.io/kandeqing/kandeqing-latest.apk)
- Release 资产直链（会 302 到签名地址）：[https://github.com/zjh1934/kandeqing/releases/latest/download/kandeqing-latest.apk](https://github.com/zjh1934/kandeqing/releases/latest/download/kandeqing-latest.apk)
- Obtainium 类 App 填仓库地址 `https://github.com/zjh1934/kandeqing`，让它自己解析
  Release 里的 `.apk` 资产；版本通知才订阅 [https://github.com/zjh1934/kandeqing/releases.atom](https://github.com/zjh1934/kandeqing/releases.atom)。

装完开一次无障碍，以后不用管。**不需要注册、不需要登录、不需要联网。**

---

## 项目认知层（AOCI）

本仓库用 [AOCI-CODE](https://github.com/aoci-spec/aoci-code) 维护一份**随 Git 受管的认知索引**：
`aoci.txt` / `aoci.meta.txt` / `aoci.code.txt` / `AGENTS.md` / `.aoci/`。
它们**不进 APK、不编译、不是源码**，但管着源码 —— 每个受管文件的职责、强关系、
对外契约，以及「光看代码推不出、删了就会改错」的硬约束（球心必须恒等触点、
不透明度 100% 必须真不透明、抓字链路只做减法、订阅源不许覆盖成单条目……）
都写在里面。`.aoci/baseline.json` 用源码 SHA-256 检测漂移，
`verify_all.py` 每轮都会拦住「改了源码却没更新认知」。详见 [docs/aoci.md](docs/aoci.md)。

---

## 如果它帮到了你

**点个 ⭐ Star 吧。** 这个项目没有推广预算，Star 和转发是它唯一能被更多需要的人看见的方式。
发现抓字不准、某个机型球会掉，欢迎提 [Issue](https://github.com/zjh1934/kandeqing/issues/new/choose) —— 附上机型和系统版本就够。

**MIT License** · 随便用、随便改、拿去二次发布都行，保留一行版权声明即可。

---

**关键词**：无障碍 · 低视力 · 剪贴板朗读 · 复制朗读 · 双悬浮球 · 弱视 · 老花 · 放大镜 · 屏幕放大 · 点读 · 朗读 · 悬浮球 · 老人手机 · 视疲劳 · 不联网 · 本地处理 · `android accessibility service` · `screen magnifier` · `select to speak` · `tap to read` · `text to speech` · `no OCR` · `on-device` · `assistive technology`
