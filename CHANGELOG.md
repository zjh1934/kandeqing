# CHANGELOG

> **怎么读这份记录**
>
> 这里只记**历史上每个版本改了什么**，从最早的球球 2.0 到当前版本，倒序排列，
> 一条不改、一条不删 —— 它是事实记录，不是介绍页。
>
> **第一次来的人不要从这里开始**：看 [README](../README.md) 或
> [项目主页](https://zjh1934.github.io/kandeqing/) 更快。
> 找某个版本改了什么，用浏览器搜索版本号即可。
>
> 对外页面怎么组织、口径怎么写、发新版要同步哪几处，统一看
> [站点契约](SITE.md)；那才是当前维护基准。本文件不随页面重做而改写历史。

---

## 3.9.33 · 回滚引导工程，回到点一下直达（versionCode 63）

> 用户一句话点破：3.9.31 / 3.9.32 是负优化。应用内点一下本来就能直接到系统无障碍页，
> 再造一层引导界面毫无意义；更可笑的是**用无障碍权限去引导开启无障碍**——服务没跑时
> 可信层没资格用，服务跑了又不需要引导开无障碍，循环论证。整体回滚。

**删掉的**
- 四个引导类：`GuidePanel`（浮层）、`GuideSteps`（分步界面）、`ArrowView`（箭头）、
  `PermissionGate`（首次弹窗索取悬浮窗权限）
- `ComboService.addTrustedView/removeTrustedView`（为引导开的可信层通道）
- `PermissionIntents` 的 `canDrawOverlays` / `overlayIntents` / `manageOverlay` /
  `accessibilityEnabled` / `gotoRestrictedSettings` / `gotoBrandPermissionPage`
- `RomOs` 的 `Step` / `steps()` / `ARROW_*` 分步结构
- `MainActivity` 里 `GuideSteps.open/onReturn/close`、`GuidePanel.hide` 与索取弹窗
- 两张负优化预览图 `ui_3931_guide_panels.png` / `ui_3932_guide_steps.png` 及渲染函数

**留下的**：`RomOs` 的 `overlayPath` / `accessibilityPath` / `extraHint` 三套静态文案
（只供文档与排障，不驱动任何运行时界面）；`PermissionIntents` 的分级跳转与可解析性预检；
点「无障碍权限」→ `ACTION_ACCESSIBILITY_SETTINGS` 一下直达，**不弹窗、不索取额外权限、
不新增中间界面**。各品牌开关藏在哪，写在[给长辈的图文说明](使用说明.md)里，看一眼再过去。

**口径全部改回**：中英 README、落地页、长辈说明、站点契约、开发者文档、推广素材不再写
「分步引导 / 带箭头 / 可信层 / 引导面板」，并如实写明这次为什么回滚；
`docs/SITE.md` 把「不许用权限引导开同一个权限」写成红线。

**防复活**：`verify_perm.py` 重写成反负优化门禁，断言四个类已删净、MainActivity 直达、
服务里无可信层通道、不索取悬浮窗权限、对外口径不再吹引导层，含反向注入。
AOCI 认知卷删 4 个 Entry、S 字段与 AGENTS 红线改写，受管文件 84 → 80。
11 套自检三轮全绿，CI 真编译通过。

固定签名与上一版一致，**可直接覆盖安装**。

---

## 3.9.32 · 引导重做：设置页用可信层，首次用带箭头的分步引导（versionCode 62）

> 3.9.31 真机上「最关键的系统设置页显示不出引导面板」，反而浮在 App 内/其他应用上。
> 这版查清根因并换掉做法，不是调参数。抓字、放大、球定位与形态、剪贴板、TTS、
> 诊断日志、业务电路一行没改。

**根因不是权限没给，是系统主动隐藏**：Android 12 起 `HIDE_OVERLAY_WINDOWS` +
`setHideOverlayWindows(true)`，Settings 侧 `SYSTEM_FLAG_HIDE_NON_SYSTEM_OVERLAY_WINDOWS`
（`hideNonSystemOverlayWindows`、`HideNonSystemOverlayMixin.onStart()`、`addSystemFlags()`、
`addPrivateFlags()`），无障碍服务警告弹窗还会直接改 `privateFlags`。
这是防止「悬浮窗诱导用户开启无障碍」的安全设计，普通第三方应用绕不过，
要 LSPosed hook 或系统签名才行（见 Android 官方「保护敏感活动」与 AOSP 设置页实现分析）。
`TYPE_APPLICATION_OVERLAY` 在系统设置页必然被隐藏，抄任何权限库都改变不了。

**改成两层**
1. **服务已在跑**：`ComboService.addTrustedView()` 用服务的 Context 添加
   `TYPE_ACCESSIBILITY_OVERLAY` —— 系统信任的窗口，**不受上面那套隐藏机制影响**，
   能盖在系统设置页上，带箭头指「点哪里」；`GuidePanel` 记录用的是可信层还是应用层，
   诊断日志里能看见。
2. **首次开启、服务没跑**：可信层还没资格用，照
   [GKD 的 HyperOS 完整授权流程](https://gkd.li/guide/) 做**应用内带箭头的分步引导**。

**新增两个类**
- `GuideSteps`：挂 `decor` 的应用内引导层。`RomOs.steps()` 按品牌拆 2~3 步
  （小米第 1 步就是「受限制的设置」），每步一个直达按钮
  （`gotoRestrictedSettings` / `gotoAccessibility` / `gotoBrandPermissionPage`），
  从设置页返回自动推进下一步，开好自动收起，**只在引导流程中存在、不跨应用常驻**。
- `ArrowView`：代码自绘箭头 + 目标圈，三种方向，标出「点哪里」。

**用户可见的变化**：点「无障碍权限」先出带箭头的分步卡片，而不是直接跳设置页；
每步按钮直达那一页；从设置页退回自动走下一步；小米的「受限制的设置」有独立一步。
中英 README、落地页、长辈说明、站点契约、开发者文档全部改成这个口径，
**明确写出系统设置页会隐藏第三方浮层**，不再承诺「设置页上一定有浮窗」。

**预览与门禁**：`docs/preview/ui_3932_guide_steps.png` 改前/改后对照（代码自绘，
画出来看过后修了黑底、箭头坐标、缺字方块三处）；`verify_perm.py` 新增可信层双窗口类型、
分步箭头、引导生命周期、系统隐藏机制写进文档等断言，含反向注入。
AOCI 认知卷登记 2 个新类并写红线。11 套自检三轮全绿，CI 真编译通过。

固定签名与上一版一致，**可直接覆盖安装**。

---

## 3.9.31 · 悬浮窗权限索取 + 品牌化无障碍开启引导（versionCode 61）

> 这一版做两件事：**要悬浮窗权限**，并用它**在翻系统设置页时浮出引导面板**；
> 顺带把项目文件与 GitHub 页面里「纯 Java / 零依赖」这类过时口径改掉。
> 抓字、放大、球定位与形态、剪贴板、TTS、诊断日志、业务电路一行没改。

**为什么需要悬浮窗权限**：点「无障碍权限」跳到系统设置页后，本应用会被压到后台，
普通弹窗就看不见了。有了「显示在其他应用上层」，才能把开启步骤浮在设置页上方，
一步步提示到开关打开为止。这个权限只用来显示引导面板，不读屏幕内容、不联网。

**借鉴了成熟方案，不是手搓**：读了
[XXPermissions](https://github.com/getActivity/XXPermissions) 的
`SystemAlertWindowPermission.getPermissionSettingIntents`（按 Android 版本 + ROM 依次列候选 Intent）、
`PermissionUtils` 的 `queryIntentActivities(MATCH_DEFAULT_ONLY)` 预检、
`BindAccessibilityServicePermission` 的结论（普通应用只能用
`ACTION_ACCESSIBILITY_SETTINGS`，无法直达单应用详情页），以及
[settingscompat](https://gitcode.com/gh_mirrors/se/settingscompat) 的 `RomUtil` / 私有 Intent 兜底思路。
按本工程构建方式落地为四个类，不引入运行时依赖。

**新增四个类**
- `RomOs`：识别 HyperOS/MIUI、EMUI/MagicOS、ColorOS、OriginOS/FuntouchOS、One UI、Flyme、原生；
  每个品牌各给 `overlayPath` / `accessibilityPath` / `extraHint` 三套文案，含小米「受限制的设置」解锁步骤。
- `PermissionIntents`：`Settings.canDrawOverlays` 检测、`ACTION_MANAGE_OVERLAY_PERMISSION` + package URI、
  MIUI/魅族私有页、应用详情页等分级候选；跳转前查可解析性，`catch (Throwable)` 依次兜底。
- `PermissionGate`：首次打开弹窗索取悬浮窗权限，可点「以后再说」，拒绝不影响其他功能。
- `GuidePanel`：系统设置页上方的悬浮引导面板，按品牌显示大字路径与提示；
  `TYPE_APPLICATION_OVERLAY`（26+）/ `TYPE_PHONE` 分支、`FLAG_NOT_FOCUSABLE | FLAG_NOT_TOUCH_MODAL`，
  不抢焦点、不拦系统弹窗；「去开启」「收起」两个按钮，开好权限回到前台自动收起。

**界面与口径**
- 点「无障碍权限」时先起面板再跳设置页；`onResume` 且服务已运行则自动 `hide()`。
- 中英 README、落地页、使用说明、隐私相关措辞同步：第一次要给一次悬浮窗权限、
  面板按手机品牌给路径、**不能替你点开关**（两个权限必须本人在系统页确认）。
- **项目文件与 GitHub 页面口径改掉**：`CONTRIBUTING.md` / `docs/开发者.md` / `docs/推广素材.md`
  不再把语言选型或依赖数量写成架构原则或卖点，改为如实描述当前构建方式与参考实现；
  `docs/SITE.md` 新增「权限引导口径」章；`docs/开发者.md` 补主要类、权限引导主链与借鉴说明。

**预览与门禁**：新增 `docs/preview/ui_3931_guide_panels.png`（三个品牌面板对照，
代码自绘并与 `RomOs.java` 文案做一致性断言；画出来看过后把卡片改成按内容高度、按钮紧跟内容，
并规避字体缺字方块）。新增 `verify_perm.py` 权限引导门禁（含反向注入），
`verify_all` 由 10 套变 **11 套**；AOCI 认知卷登记 5 个新文件，红线写入 S 字段，受管文件 77 → 82。

固定签名与上一版一致，**可直接覆盖安装**。

---

## 3.9.30 · 右下角总开关对齐修复（versionCode 60）

> **先回滚了上架收敛**：上一轮为「准备上架市场」做的一批改动（compileSdk/构建链、
> 无障碍声明、隐私政策网页、上架清单、发布包门禁、合规入口等）全部撤回，
> 代码回到 3.9.29 页面重做完成后的状态。**不上架了**，这一版只修一件事。

**修了什么**（真机截图反馈：右下角绿球开关没对齐、大小不对）
- 根因：底部条 `wrap.setGravity(Gravity.BOTTOM)` 让 56dp 的球与约 62dp 的胶囊
  **底部对齐**，球顶部低一截；球比胶囊小 6dp，光晕半径又超出 View 边界被裁成不对称。
- `Theme.FAB` 56 → **62**（与 `NAV_H` 等高），`FAB_R` 28 → 31。
- 底部条改 `CENTER_VERTICAL`，球显式 `LinearLayout.LayoutParams(62,62)` 且
  `flp.gravity = CENTER_VERTICAL`，与胶囊同一水平中线；间距 12dp 不变。
- `setClipChildren(false)` / `setClipToPadding(false)`；光晕半径收进 View 边界，四周完整。
- 预览器同步真实尺寸，新增 `docs/preview/ui_3930_fab_align.png` 改前改后对照；
  `verify_ui.py` 加了对齐、尺寸、裁剪三条断言，防止改回去。

**没动**：抓字、放大、球定位与形态、剪贴板、TTS、诊断日志、四个设置页结构、
业务电路一行没改。固定签名与上一版一致，**可直接覆盖安装**。
页面版本号同步到 3.9.30，订阅源由 CI 自动追加这一条。

---

## 对外页面全部重做（本次只改页面与文档，未发版）

- 依据新建的 [站点契约](SITE.md) 从零重写 20 个对外页面，**不沿用旧版任何章节**：
  旧稿的「30 秒看懂 / 为什么 GitHub 上找不到第二个 / 版本流水账 / 三个真实场景」整条叙事线废弃。
- 基准是优秀开源项目的做法：README 是落地页不是文档（约 120 行）、3 秒 → 30 秒 → 60 秒、
  九段骨架、唯一主 CTA、诚实边界前置、Link don't duplicate、按受众拆文档、活数据、零外部资源。
- 中英 README、落地页、使用说明、隐私、安全、贡献、行为准则、开发者、AOCI、设计文档、
  推广素材、下载页、Issue/PR 模板全部重写；本文件只新增导读与这一条，**2318 行历史条目一字未改**。
- 新增 `tools/render_site.py`，从 `index.html` 读回色值代码自绘四张预览；
  逐张看完修了四处：字体方块、放大镜压字、手机标注被裁、对照图标题被遮挡。
- `verify_pages.py` 按新契约重写，含反向注入自测；AOCI 认知卷把 `docs/SITE.md`
  与 `tools/render_site.py` 纳入受管（77 个文件），并写入站点契约红线。
- **App 代码、抓字、球、TTS、剪贴板、诊断日志一行没动**；版本仍 3.9.29 / versionCode 59，
  安装包字节与签名未变，不需要重新下载。

---

> **3.9.29 · 五处按反馈清理（versionCode 59）**
>
> 用户连着点名五处：「主页的调节两个字删掉」「语速和音调这两条上移到读多少的下面」
> 「复制后点绿球最稳这一段删掉」「更多页的设置俩字删掉」
> 「更多页的第一段两个悬浮球以及这一段以及右边的已连接整块删掉」。
>
> **逐条落地**
> - `pageRead()` 不再有独立「调节」组；两个 `sliderRow` 并进「声音」组，
>   顺序 `spEngine / spVoice / spScope / 语速 / 音调 / btnTry`，试听按钮落在该卡片末尾。
> - `clipHint`（「复制后点绿球最稳 · 自动读受系统限制 · 不联网不记内容」）整个删除。
> - `Ui.group` 增加 `title == null` 分支（只跳过标题 `TextView`，卡片与分隔线不变）；
>   `pageMore()` 传 `null`，「设置」两字消失。
> - `ballStateRow()` 整个方法、`tvConn` 字段、`refreshStatus()` 里的
>   `tvConn.setVisibility(...)` 全删，即「悬浮球 / 两个独立小球 / 开关在右下角 / 已连接」
>   那一整块都不再显示；更多页只剩无障碍权限一条 + 主题分段 + 关于 / 分享 / 其他。
>
> **一条没动的**：`prefs.setScale(s)` / `setHoldMs(v)` / `setRate(v/100f)` /
> `setPitch(v/100f)`、无障碍校验、`ComboService.refresh()`、复制朗读与自动朗读两个开关、
> 诊断日志、抓字、放大、剪贴板、TTS。`Ui.caption` 别处仍在用，保留。
> `verify_ui` 新增 12 项防复活断言，把「无调节 / 并组 / 无长说明 / 无设置标题 /
> 无状态卡」与「四个存值回调仍在」一起钉住；旧断言里要求「已连接」存在的一律反转。
>
> **画出来看、看到不合适改了**：`tools/render_ui.py` 同步四页预览与弹层背景
> （弹层背景页也不再有「调节」组），新增 `tidy_before_after()` 画 3.9.28 改前 /
> 3.9.29 改后两列对照（含深色版），共 24 张预览，统一 `ui_3929` 前缀。
> 逐张看完修了两处：① 右列第一版只画了三个下拉和试听，没画出已并入声音组的
> 语速音调 → 补齐；② 底部两列长说明互相重叠、压到左列内容 → 拆成各自两行短文案。
> 弹层预览的说明文字也上移 8dp，避免压住「声音」标题。
>
> 中英 README、落地页、SECURITY、开发者文档、推广素材、设计文档、CI 说明、
> `repo-meta.json`、Release 说明全部同步。固定签名不变，可直接覆盖安装。

> **3.9.28 · 删掉放大页「实时预览」整块（versionCode 58）**
>
> 用户圈出放大页顶部「实时预览」组（示例文字「清晨的阳光落在书页上」+ 右侧蓝色小圈），
> 一句「删掉，没有意义」。它唯一作用是拖倍率滑块时把那一行字按比例缩放，
> 既不能预览真实屏幕内容，也不帮人判断该调多少，还常驻占掉首屏一整块。
>
> **删除范围（做减法，不留死代码）**
> - `MainActivity.pageZoom()` 的「实时预览」分组、`zoomPreview` 字段、
>   倍率回调里的 `zoomPreview.apply(s)`；放大页直接从「参数」开始。
> - 整个 `ZoomPreview.java`、`Ui.previewRow()`、`Theme.ROW_PREVIEW` 常量。
> - AOCI 认知卷里的对应条目、`docs/开发者.md` 里的旧表述。
> - `Theme.OVERLAY / CTRL_R` 别处仍在用（球形态预览、分段控件、说明框），保留。
>
> **一条没动的**：`prefs.setScale(s)`、`prefs.setHoldMs(v)`、
> 「放大时悬浮球跟着变大」开关、服务刷新、抓字、放大、剪贴板、TTS、诊断日志。
> `verify_ui` 新增 9 项防复活断言，连「倍率回调仍存值」一起卡住。
>
> **画出来看、看到不合适改了**：`tools/render_ui.py` 新增 `zoom_before_after()`，
> 画 3.9.27 改前 / 3.9.28 改后两列对照（含深色版），共 22 张预览。
> 逐张看完修了两处：① 底部两列说明文字互相重叠 → 拆成各自两行；
> ② 说明文字压住底部导航胶囊 → 移到中部空白区。
>
> 中英 README、落地页、SECURITY、开发者文档、推广素材、设计文档、CI 说明、
> `repo-meta.json`、Release 说明全部同步。固定签名不变，可直接覆盖安装。

> **3.9.27 · 弹层按开源源码重做：Wrap 矮卡 + 灰色小条可往下扒收起（versionCode 57）**
>
> 反馈：「那个下载器它完全是开源的」「卡就这么高一点，你覆盖层却覆盖了几乎满屏」
> 「人家上面那个小灰色的小条是可以往下扒收起的，回头你也扒不动」。
>
> **先认两句错**：① 上一版我写「那个下载器闭源，拿不到源码」是错的。
> 已核实 **FluxDown 完全开源**：`https://github.com/zerx-lab/FluxDown`，AGPL-3.0，
> Rust 引擎 + Kotlin/Compose Android 端，6.4k stars。② 之前确实没读它的代码，
> 只对着截图猜。这回真去读了：
> - `mobile/Android/fluxui/src/main/java/com/fluxdown/fluxui/overlay/FluxSheet.kt`
> - `mobile/Android/app/src/main/java/com/fluxdown/app/feature/devices/AddHostSheet.kt`
>
> **源码里写得很清楚**：
> - `FluxSheetDetent.Wrap` 是默认档，`fill = detent != Wrap`，
>   测量用 `Constraints(sheetW, sheetW, 0, maxH)` → **卡片按内容量高度，不写死**；
>   `AddHostSheet` 传 `detent = if (pairMode) Full else Wrap`。
> - 「把手 + 头」整体是个 `.draggable(Orientation.Vertical)` 的 Column，
>   把手容器 **24dp 高**、小灰条 38×4dp，不是个只能看的装饰。
> - `dismissPx = 90.dp`、`flingPx = 600.dp/s`；`onDragStopped` 里
>   `raw > 0 && (raw > dismissPx || velocity > flingPx)` → 收起，
>   否则 `animate(raw, 0f)` 回弹；向上拖 `raw < 0` 时 `/5f` 阻尼。
> - 遮罩是 `Modifier.fillMaxSize()` 全屏半透明（**全屏遮罩是它的原设计**），
>   真正要改的是白卡高度，这点按源码对齐。
>
> **按源码改的（`Ui.SelectRow`）**
> - 删掉 `visible * 56 + 12` 写死高度和多余的「取消」footer；
>   卡片改 `WRAP_CONTENT` 贴底，3 个选项就 3 个选项高（约 250dp）；
>   只有超过 6 项才封顶到屏高 60%，`ScrollView` 可滚。
> - 把手放进 24dp 高容器，和标题行合成 `dragRegion`，整体装 `OnTouchListener`：
>   下拉 1:1 跟手、上拖 5 倍阻尼、遮罩 `ColorDrawable.setAlpha` 跟着渐隐；
>   松手位移 >90dp 或速度 >600dp/s 就下滑收起，否则动画回弹到 0。
> - 右上 X、点遮罩、拖够都走同一个 `dismissSheet()`，
>   带 `sheetDismissing` 防重入、`reduceMotion` 直通；
>   打开与收起各一次 `Haptics.tap()`（对应源码 `gestureStart/gestureEnd`）。
> - 选项行 56 → 52dp，卡片更紧凑；**回调 `cb.on(pos)`、单开 `sOpen` 保护一条没动**。
>
> **画出来看、不合适改了**：`tools/render_ui.py` 重画 **20 张**（新增
> `ui_3927_sheet.png` / `ui_3927_sheet_drag.png` 及深色两版）。
> 逐张看完修了三处：① 第一版遮罩画成不透明灰，整屏看不见底层页面 → 改真半透明合成；
> ② 说明文字压在底层「音调」行上 → 移到顶部空白区；
> ③ 深色拖动版漏挂 → 补进 `main()` 并重出。
>
> `verify_ui.py` 新增「按 FluxSheet.kt：Wrap / 把手下拉 / 90dp 与 600dp/s / 回弹」
> 11 项断言，旧「取消胶囊」断言反转为禁止；`verify_all` 10 套三轮全绿。
> 中英 README、落地页、SECURITY、开发者文档、推广素材、设计文档、CI 说明、
> Release 说明全部同步。固定签名不变，可直接覆盖安装。

> **3.9.26 · 砍掉没用的大字与常驻卡片，补上真正的切页交互（versionCode 56）**
>
> 反馈：「那个大字你留有什么意义呢」「悬浮球、无障碍权限这么大一块常驻顶部是做
> 尚方宝剑吗？这不应该是设置的一部分吗」「更多页面应该有设置、关于、分享这些模块」
> 「像界面左右滑动、各个选项卡之间的震动反馈，这些甚至我没说到的优秀的地方你一点都没学到」
> 「定稿前最好画出来自己看一眼是什么垃圾」。
>
> **先认一句**：那个下载器 App 是闭源的，拿不到它源码，手上只有 9 张截图。
> 这轮是按截图里的交互意图 + Android 平台通用做法自己实现的
> （`GestureDetector` / `Haptics` / `ScrollView`），不是抄它的代码。
> 之前说「对齐设计语言」指的是视觉层级，这点之前没讲清。
>
> **① 大字与尚方宝剑全清**
> - 删掉 `Ui.pageTitle()` 与四个页面的调用，32sp「朗读 / 放大 / 悬浮球 / 更多」全部消失；
>   靠底部导航选中态识别当前页就够。
> - `masterControl()` 拆成 `ballStateRow()`（只读状态，明写「开关在右下角，不在这里重复摆」）
>   和 `accessRow()`（无障碍权限状态行），**只在 `pageMore()` 里出现**；
>   `onCreate()` 的 root 不再挂它，四个页面顶部都干净。
> - 删掉已无任何调用的 `glyphFor()` / `iconTile()` / `tileLp()`，顺手把最后一个图标方块也清了。
>
> **② 更多页重排成四模块**：设置（悬浮球状态 / 无障碍权限 / 主题）、
> 关于（版本、隐私、诊断日志）、分享（推荐、微信号）、其他（滑动提示、二维码）。
> 原有控件一个没丢，状态卡里**不再重复摆开关**，右下角红绿开 / 关球仍是唯一开关。
>
> **③ 左右滑动切选项卡（新交互，不是等提醒才做）**
> - `setupSwipe()`：`sv` 装 `GestureDetector`，`onFling` 要求 `|dx| > 72dp`、
>   `|vx| > 500` 且 `|vx| > |vy| × 1.3`，向左下一页、向右上一页，到边界不越界。
> - **滑块避让**：`ACTION_DOWN` 按全局可见 Rect 递归 hit-test，落在 `SeekBar` 上
>   整段手势禁用，横向拖数值不受影响。
> - **弹层避让**：新增 `Ui.SelectRow.isAnyOpen()`，底部弹层打开时不切页。
> - `OnTouchListener` 一律 `return false`，竖向滚动与所有控件点击照旧。
> - `switchTab(idx, dir, fromSwipe, force)`：点 tab 与滑动走同一入口；
>   每次真正切换 `Haptics.tap()` 一次轻震动（受「震动反馈」开关控制），
>   首次进入用 `force` 重建但不震；切走保存、切回恢复每页滚动位置；
>   带轻微水平位移方向感，`Ui.reduceMotion()` 时只保留淡入。
>
> **④ 功能电路一条没断**（用户上一轮特别交代过）：`verify_ui.py` 新增
> **28 项**「控件→回调→存值→生效」断言，逐条核对两个剪贴板开关、放大球、贴边、
> 震动、六个滑块、引擎、音色、读多少、试听、主题、诊断日志、恢复默认、分享、
> 红绿球开关、无障碍行，以及四种行组件桥接与 `Prefs` / `ComboService.refresh()`。
> 上一轮修过的 `SelectRow` 回调、`switchRow` 回调、音色接线全部仍在。
>
> **⑤ 画出来看、不合适改了**：`tools/render_ui.py` 重画 **18 张**预览
> （文件名统一 `ui_3926_*`），新增 `ui_3926_swipe.png` 滑动示意与深色版。
> 逐张看完修了三处：① 四页总览里底部导航图标与代码 `NAV_*` 对不上，复核 glyph 分支；
> ② 改前 / 改后对照的「改前」侧还画着旧密排版，**没画出用户骂的那两个东西**，
> 重画成 3.9.25 真实的 32sp 大字 + 每页常驻状态卡，对照才成立；
> ③ 更多页内容变长后底部导航盖住「其他」组，动态视口生效后复查深色版确认不遮挡。
>
> 中英 README、落地页、SECURITY、开发者文档、推广素材、`repo-meta.json`、
> 设计文档、Release 说明、CI 说明全部同步。固定签名不变，可直接覆盖安装。

> **3.9.25 最终修订 · 砍重复图标 / 红绿开 / 关球 / 无障碍一条行 / 底部弹层（同一版本）**
>
> 反馈（附 3 张新截图：切换主机弹层、BitTorrent 设置页、诊断页）：
> 「这些小图标，状态滑块的图标、设置的图标，一模一样的图标堆在一起多难看，
> 要么贴切重新设计要么砍掉」「把悬浮窗开关放在右下角，人家是个加号，
> 咱们就是一个红绿太阳，红台一个关字、绿台一个开字」「去打开无障碍权限这个按钮
> 做那么大，人家就是一条啊，右边一个已开启 / 去开启」「就像那些折叠的菜单，
> 你看人家是怎么处理的」「你没去动脑子看图像」。
>
> **逐张看完三张新截图才明白的**：人家的图标**不是每行都塞**。
> 设置页只有「账户 / 本机 / 通用 / 外观 / 通知」这类导航实体行和
> 「运行诊断 / 复制报告 / 分享报告」动作行有图标；BitTorrent 页整页零个图标方块，
> 诊断页的参数 / 状态行也全无图标，只有动作行是蓝色文字 + 20dp 小图标。
> 我们第一版 `glyphFor()` 把所有滑块映成 `SLIDER`、所有设置映成 `SETTINGS`，
> 一屏三四个一模一样的方块堆着，确实难看。
>
> **改了什么**
> - **砍重复图标**：`SelectRow` / `sliderRow` / `switchRow` / `actionRow` / `plainRow`
>   全部去掉 `iconTile()`；`Ui.iconTile()` 全 App 只在 `masterControl()` 状态卡调用 **1 次**。
>   `actionRow` 改成蓝色 15sp 文字 + 左侧 20dp 线性小图标（无方块、无右侧箭头），
>   三个动作分别用 `SHARE` / `COPY` / `DOC`，互不重复（原来诊断日志误用 `CHEVRON`，改 `DOC`）。
> - **右下角 FAB 改红绿开 / 关球**：`FabBall` 从 `FrameLayout` + 十字加号改成自绘 `View`，
>   `RadialGradient` 画外圈柔光 + 中心亮边缘深的圆台，白色粗体「开」/「关」居中；
>   `on ? Theme.SUCCESS : Theme.DANGER`，绿台开、红台关。十字加号与绿点角标全删。
>   仍独立浮起、与胶囊留 12dp 间隙、`setElevation(4dp)`。
> - **无障碍权限从大按钮改成一条行**：删掉 `bAcc` 那个占满整行 46dp 的蓝色胶囊和
>   `tvState`，改成 `accRow` 一条 56dp 行 —— 左「无障碍权限」+ 灰副标题
>   「按住放大、点字朗读都靠它」，右侧 `tvAccState` 小胶囊：
>   `acc && running` → 绿底「✓ 已开启」；未开 → 蓝底「去开启」；服务停了 →「去重启」。
>   整行可点。`refreshStatus()` 同步更新。`Theme` 加 `SUCCESS_SOFT` / `DANGER_SOFT`。
> - **折叠菜单改底部弹层**：`SelectRow` 删掉内联 `menu` 下拉，改成挂 Activity
>   `decorView` 的全屏 `FrameLayout`（`Theme.SCRIM` 灰遮罩，点遮罩关闭）+
>   `Gravity.BOTTOM` 22dp 圆角白卡（drag handle、20sp 标题、`GlyphView.CLOSE` 叉号）+
>   `ScrollView` 装选项（最多 6 项高度，音色列表长也能滚）+
>   选中项 `ACCENT_SOFT` 浅蓝底 + 蓝色 `CHECK`、未选中 `Theme.circle(TRANSPARENT,…)` 空心圆 +
>   底部描边「取消」胶囊。点击仍走 `setSelection(pos)` → `cb.on(pos)`，
>   `sOpen` 弱引用单开保护不变，回调电路一条没丢。
> - **`switchRow` 新增 5 参重载**带灰色副标题（学「启用 BitTorrent / 启用 BT 下载…」），
>   行容器从固定 `rowLp` 改 `WRAP_CONTENT + minimumHeight`，两行文字不再被裁。
>   剪贴板两个开关补上说明，原来的长提示移到组外。
> - **业务电路零改动**：`setBallOn(boolean)` 里 `prefs.setBallOn`、`ComboService.refresh()`、
>   `accOn()` / `isRunning()` 校验、`openAccSettings()` 两条提示、`postRefresh`、
>   `syncSwitch` 回环保护全在；设置页十来个开关仍用 `makeSwitch()`。
>
> **画出来看、不合适改了**：渲染器重画成无图标方块版，新增 `sheet()` 产出
> `ui_3925_sheet.png` / `ui_3925_dark_sheet.png` 底部弹层说明图，`fab_states()` 改成红绿两态，
> 共 **16 张**预览。逐张看完修了：① 更多页两个分享行又用了同一个 link 图标 → 改
> `share` / `copy` / `doc` 三种；② 隐私行画了 shield 图标但代码是纯文字 → 改纯文字；
> ③ 状态卡还写着「右下角 + 一键开关」→ 同步成红绿球；
> ④ 朗读页内容变长后底部导航盖住剪贴板说明 → `finish()` 在内容超 900dp 时把画布一起拉长；
> ⑤ 试听按钮贴卡片边没有留白 → 内收 16dp；⑥ 弹层右上画成向下箭头而不是 X、
> 底部大片空白、没有「取消」胶囊 → 改叉号、画布缩到 560dp、补描边胶囊；
> ⑦ 两个分享行图标与代码不一致 → 渲染器与 `MainActivity` 逐条对齐。
>
> `verify_ui.py` 新增 4 组断言（无重复图标 / 无障碍一条行 / 底部弹层 13 项 /
> 红绿球 15 项），并把旧「每行都带图标」「蓝底白 +」断言全部改成反例禁止；
> `verify_pages.py` 校验落地页挂了弹层图；AOCI 认知卷把四条精髓写进 S 字段。
> 四个改动 Java 文件用 Java 解析器逐文件语法通过。

> **3.9.25 修订 · 拿到了那个「+」的精髓（同一版本，未额外发版）**
>
> 反馈：「下面的四五个选项卡、右下角那个加号是不是很适合作为我们的悬浮窗开关？
> 它跟左边的选项卡是不连在一起的，你是没看懂吗？」—— 上一版确实没看懂：
> 把四个 tab 全塞进一条 320dp 胶囊、顶部又摆了个 Switch，等于把这套设计的
> **分离结构**抹平了。
>
> **重做**
> - `bottomNav()` 改水平：左侧 `navRow` 白胶囊占 `weight=1`（渲染约 252dp）装四个 tab，
>   右侧 `Ui.FabBall` 是**独立的** 56dp 蓝色圆 + 按钮，中间 `rightMargin=12dp`，
>   `setElevation(4dp)` 浮起。`fabBall` 与 `navRow` 是兄弟节点，不在胶囊里。
> - `Ui.FabBall`（新组件，`FrameLayout`）：`GlyphView.PLUS` 画十字，
>   `setOn(boolean)` 切换开 / 关两态 —— 开启蓝底白 + 且右下角绿点表示服务运行中，
>   关闭白底描边灰 +；`contentDescription` 同步，无障碍可读。
> - 这个 + 是**悬浮球唯一开关**：点击 `setBallOn(!prefs.ballOn())` → `refreshStatus()`。
>   原来 `swBall` 的 `OnCheckedChangeListener` 整段逻辑一字不漏搬进 `setBallOn(boolean)`：
>   `prefs.setBallOn` 读写、`ComboService.refresh()`、`accOn()` 校验、
>   `ComboService.isRunning()` 校验、`openAccSettings()` 两条提示、`postRefresh`、
>   `syncSwitch` 回环保护全保留。`Ui.makeSwitch()` 仍供设置页开关使用。
> - `masterControl()` 删掉 Switch，改成图标方块 + 主标题 + 副标题
>   「两个独立小球 · 右下角 + 一键开关」+ 右侧绿点「已连接」的状态卡，
>   `refreshStatus()` 按 `acc && running` 控制徽标显隐。顶部不再重复开关。
> - `Theme.java` 加 `FAB = 56` / `FAB_R = 28`；`GlyphView` 加 `PLUS = 21`。
>
> **画出来看、不合适改了**：`tools/render_ui.py` 的 `bottom_nav()` 重画成分离结构，
> 新增 `fab_states()` 产出 `ui_3925_fab.png` / `ui_3925_dark_fab.png` 两态说明图。
> 逐张看完修了三处：预览里状态卡还画着旧 Switch（代码已删，图文不一致）、
> 两态标签文字重叠、说明图底部文字被裁（画布 420→460dp）。
> 定稿共 14 张预览，已挂到 Pages 的「看得见的改动」区块。
>
> `verify_ui.py` 新增「独立 + FAB 是悬浮球唯一开关，业务电路一条不少」13 项断言，
> 并把旧的主开关断言改成 FAB 断言；`verify_pages.py` 校验落地页挂了 FAB 图。
> 四个改动 Java 文件用 Java 解析器逐文件语法通过。

> **3.9.25 · 设置界面整套重做，对齐 FluxDown 风格（versionCode 55，可覆盖安装）**
>
> 反馈：「这个软件的前端交互和 UI 设计我很喜欢，我们的 UI 要对齐这一边，前端 UI 要重做」，
> 附 6 张界面截图（账户 / 新建下载 / 设置 / 设备 / 订阅源 / 下载）。
> 并明确要求「做出来以后用代码把那个图画出来给你看一下，不合适改掉再交付」。
>
> **从截图里提炼的设计语言**：极浅冷灰底 `#F6F8FB` + 纯白大圆角卡片（20dp）、
> 分组小标题在卡片外、每行左侧 40dp 圆角图标方块 + 线性图标、超大页面标题（32sp）、
> 主标题 / 灰色副标题两行层级、蓝色实心胶囊按钮与描边胶囊次按钮、
> 三列统计卡片、底部**悬浮白胶囊导航**（选中态浅蓝圆角高亮），整体大留白、无重色块。
>
> **代码改了什么**
> - `Theme.java` 换成 FluxDown 色板：`BASE #F6F8FB` / `RAISED #FFFFFF` /
>   `ICON_BG #F1F5FB` / `DIVIDER #EDF0F5` / `ACCENT #2F6BFF` / `ACCENT_SOFT #E8F0FF` /
>   `TEXT #171B22` / `TEXT_2 #8A93A0`；深色主题对应一套深色 token。
>   圆角 `CARD_R 12→20`、组距 `GAP_GROUP 8→18`、行高 `ROW_* 44→56`、
>   滑块行 `48→64`、命中区 `HIT 44→48`；新增 `TILE/TILE_R/TITLE_XL/CARD_PAD/NAV_H`。
> - `Ui.java`：新增 `pageTitle()` 超大标题、`iconTile()` 图标方块、`glyphFor()` 标签→图标映射、
>   `tileLp()`；`GlyphView` 扩展 11 种线性图标（喇叭 / 滑杆 / 剪贴板 / 调色 / 齿轮 /
>   文档 / 盾 / 搜索 / 电源 / 链接 / 铃），图标尺度 `0.22→0.30` 让 20dp 里更清楚。
>   `group()` 去掉蓝色竖条，改成卡片外灰色组标题 + 白卡片 + 16dp 内缩分割线。
>   `body 13→16` / `caption 11→12` / `value 13→15`；主按钮改蓝色胶囊、次按钮改描边胶囊；
>   `navItem()` 选中态改浅蓝圆角胶囊。下拉、开关、滑块、动作、普通行全部自带图标方块。
> - `sliderRow` 重构成「图标 + 纵向内容」两段式，滑块不再被固定行高裁切（延续 3.9.21 教训）。
> - `MainActivity.java`：四个页面各加大标题；`masterControl()` 改成图标方块 +
>   主副标题 + 开关的大卡片；`bottomNav()` 从贴底白条 + 分割线改成悬浮白胶囊；
>   root 留白 `12→20dp`。
> - **业务电路零改动**：`OnToggle` 回调、`syncSwitch`、`Prefs` 读写、无障碍开关流程、
>   `ComboService.refresh()`、TTS 音色接线、诊断日志、抓字、放大、球心对齐、
>   四态形态、剪贴板链路、两个独立球，全部原样。
>
> **画出来看、看到不合适就改了**：新增 `tools/render_ui.py`，从 `Theme.java`
> 读回色值（带 `check_tokens()` 一致性校验），用 PIL 代码自绘四个页面 +
> 改前/改后对照 + 四页总览，共 12 张图。逐张看完修了五轮：
> ① 描边圆被填成黑心，图标方块和底部导航全变黑球 → `circle()` 支持无填充；
> ② 悬浮导航压住「剪贴板」「行为」组 → 渲染器按内容高度裁切，导航画在内容之后；
> ③ 值与右侧箭头挤在一起、对照图把改后导航裁掉 → 值右对齐内收、对照画布按新图实际高度定。
> 定稿图见 `docs/preview/ui_3925_*.png`，已挂到 Pages。
>
> `verify_ui.py` 重写 3 条过时断言并新增 2 条（FluxDown 风格 12 项逐条校验、
> 渲染器与 Theme 同源 + 12 张预览图存在），`verify_all` 仍 10 套三轮 + CI 构建前一步。
> 全站页面（README 中英 / 落地页 / 安全页 / 开发者文档 / 推广素材 / 仓库简介 /
> Release 说明）同步到 3.9.25，新增 [docs/app-ui.md](docs/app-ui.md) 记录设计依据。

> **3.9.24 · 设置页开关有了椭圆底（versionCode 54，可覆盖安装）**
>
> 反馈：「软件里的这些开关开启和关闭状态下没有椭圆底，按钮不明显」。
> 截图里「复制朗读」「复制后自动朗读」只剩一个灰 / 蓝圆点，轨道几乎看不见。
>
> **根因**：`Ui.switchRow` 与首页 `swBall` 都只调 `setThumbTintList` /
> `setTrackTintList`，给系统 Switch 的默认 drawable 染色。浅色主题下
> `ACCENT_SOFT` 是 `#E6EEFF`、`TRACK` 是 `#D8DDE7`，都极淡；部分 ROM 的
> 系统轨道 drawable 本身近透明 / 带 splitTrack 挖空，tint 之后就只剩实心圆点。
> 关态 thumb 还被染成 `TEXT_2` 灰、开态染成蓝，于是看起来是个孤立圆点而不是开关。
>
> **改法**：新增 `Ui.makeSwitch(Context)` 共用工厂，两处统一调用。
> 不再依赖 tint，轨道与圆钮全部代码自绘（`GradientDrawable` + `StateListDrawable`）：
> 关闭态**明确灰色胶囊底 + 白色圆钮在左**，开启态**实心蓝胶囊底 + 白色圆钮在右**；
> `setSplitTrack(false)`、显式 `setThumbTintList(null)` / `setTrackTintList(null)`；
> `SWITCH_W 48 / SWITCH_H 28 / SWITCH_THUMB 22` 三个常量进 Theme，`TRACK` 深浅主题
> 调深成 `#B8C2D1` / `#55606F` 并加 `SWITCH_EDGE` 描边；整行也可点击。
> **回调电路一行没动**：`OnToggle`、`syncSwitch`、`Prefs` 读写、无障碍开关流程全原样。
> 抓字、放大、球心对齐、四态形态、剪贴板链路、两个独立球、TTS、诊断日志全没碰。
>
> 改前 / 改后对照图 `docs/preview/switch-track-before-after.png` 用 PIL 自绘，
> 浅色 / 深色主题各四格，逐张看过：第一版四张卡片溢出画布，缩窄间距后重出定稿；
> 已挂到 Pages 的「看得见的改动」区块。`verify_ui.py` 新增 12 项开关断言，
> 防以后又退化回 tint 圆点。`verify_pages.py` 数字条把会随发版过期的「40 个历史版本」
> 改成「2.0 起逐版留档」，并保留订阅源条目数 ≥30 的活校验。
>
> 全部对外页面（README 中英 / 落地页 / 安全页 / 开发者文档 / 推广素材 / 仓库简介）
> 同步到 3.9.24，CI Release 说明、订阅源、固定直链由发版流程自动更新。

> **主页按优秀开源项目的做法重做（不重出包，版本仍 3.9.23 / versionCode 53）**
>
> 反馈是「这个主页是给人看的，设计太拉垮，要去学人家优秀开源项目主页怎么做的」。
> 先看了 Vite / shadcn/ui / Excalidraw 三个真实首页，再读开源项目网站设计指南、
> README-as-landing-page 转化拆解、AstroWind 落地页解剖与可访问性实践，
> 然后按学到的方法重排，不是换套配色。详见 [docs/design.md](docs/design.md)。
>
> **旧版的问题（可复现）**：深灰底 + 一堆小 pill + 抽象圆环大图，首屏看不到产品长什么样；
> 技术细节（订阅源、直链、CDN 缓存）挤占主视觉；4 个 section 挂在 `</footer>` 之后；
> 同一页同时展示 3.9.23 明朗七色和更早的低饱和预览，自相矛盾；对比表漏了「复制朗读」列。
>
> **这次怎么改**
> - **学 Vite**：极浅底、超大两行价值主张、一行副标题、一个实心主 CTA + 描边次 CTA、
>   下方带小图标的分步卡片、大留白。标题改成三行短句「字太小？按住放大。／不想看？点一下，／念给你听。」，
>   蓝色只强调两个结果词。
> - **学 shadcn/ui**：Hero 右侧从抽象渐变圆环换成**真实产品形态** —— 内联 SVG 画手机、
>   用药说明文字、圆形放大镜片、电蓝白球与亮绿喇叭球，加三条动作标注与图例。
>   仍是代码自绘，不用生图模型。
> - **学 Excalidraw + 数字弹药库**：新增 proof 条，40 个历史版本 / 10 套自检 ×3 轮 /
>   0 项联网权限 / 74 个受管文件 / MIT，全是能数出来的事实。
> - **学 Quickstart-first**：三步上手放在对比表之前；AOCI 认知层、订阅/下载技术细节
>   从首屏挪到「给开发者」之后（README 同步重排）；落地页把两类链接和 FAQ 收进
>   `<details>` 折叠，不占主视觉；底部重复同一个主 CTA。
> - **可信度与边界**：左侧文案 + 右侧 `AndroidManifest.xml` 片段把「零 INTERNET」变成
>   可核对的证据；新增「给谁用 / 请换工具」诚实写边界；对比表补「复制朗读」列。
> - **可访问性 dogfooding**：跳过导航链接、`:focus-visible` 三像素描边、语义化地标、
>   SVG `role="img"` + `aria-label`、表格 `<caption>`/`scope`、图片 `alt` + 懒加载、
>   按钮 ≥56px、`prefers-color-scheme` / `prefers-contrast` / `prefers-reduced-motion`、
>   移动端表格横向滚动、锚点 `scroll-margin-top`。给低视力人群做的工具，主页自己必须可读。
> - **零外部依赖**：单文件 HTML，不引 Google Fonts / CDN CSS / JS，系统字体栈 + 内联 SVG。
>   弱网访客网络再差，页面结构和文字也一定在 —— 这条写成硬约束。
> - **footer 统一放到所有 section 之后**，不再有页脚下面又冒出内容的结构错乱。
>
> **设计也纳入门禁**（`verify_pages.py` 新增 4 项，`verify_all.py` 仍是 10 套三轮 + CI 构建前一步）：
> 所有主 CTA 必须是 raw 无缓存直链；零外部依赖（不得出现 `<script` / `fonts.googleapis` /
> `cdn.tailwindcss` / 外链样式表）；可访问性基线（skip / focus-visible / 三个 prefers / aria-label /
> lazy / 语义标签）；产品示意 SVG + `<details>` 折叠；数字条与仓库实际数量对齐的活数据断言；
> `docs/design.md` 必须存在并列出参考项目。绿色只证明结构对齐，**不证明好看**，
> 视觉改动仍要人眼看桌面 / 手机 / 深色首屏。
>
> **实测**：Chromium 无头浏览器截桌面 1440 / 1024 / 768 / 390 / 320 / 195（等效 200% 缩放），
> 六个宽度都无横向溢出、无 console error、两张预览图 `naturalWidth=1200` 正常加载、
> `<details>` 可展开、深色模式高对比清晰。AOCI Code 卷补 `docs/design.md` Entry，
> 受管文件 73 → 74，Baseline 已刷新。
>
> 全部 10 套自检三轮全绿，CI 真编译通过。安装包字节、签名、Release 资产、订阅源内容均未变。

> **GitHub 全站页面同步到 3.9.23 现状（不重出包，版本仍 3.9.23 / versionCode 53）**
>
> 起因：软件一路更新到双球 + 复制朗读 + 明朗七色 + 诊断日志 + AOCI，
> 但 GitHub 上各个对外页面还停在旧口径，访客「一脸懵」。逐页盘点后统一维护：
>
> - **仓库元数据**：description 从「一个 Android 悬浮球 / One floating ball」改成
>   **两个独立悬浮球 + 复制朗读**中英双语；topics 补 `clipboard` /
>   `clipboard-reader` / `aoci`。声明文件 `docs/repo-meta.json` 随仓库走，
>   推送脚本据此同步 GitHub API，不再只靠手动改设置。
> - **README.md / README.en.md**：首屏大标题、副标题、安装步骤 3、对比表手势列、
>   mermaid 状态图（补绿球分支）、「能调什么」（补两个剪贴板开关 + 诊断日志）、
>   常见问题（补绿球不见 / 自动读不触发 / 装旧版）全部改成双球口径；
>   修掉英文页 `skip password fields` 这个**和代码相反**的描述（密码保护整套已拔除），
>   以及上一轮插入 AOCI 段时把 `green ball.` 和 `## Repository cognition` 粘在同一行的格式错。
> - **docs/index.html（Pages 落地页，问题最多）**：meta / og / title / hero lead /
>   英文段全部改成双球三动作；`「只有两个动作」`→`「三个动作，两颗球」`并补第 4 张绿球卡；
>   对比表新增「复制朗读」列；**主下载按钮从会滞后一版的 jsDelivr 同名直链改回 raw**；
>   **修结构错乱** —— 原先 4 个 section 挂在 `</footer>` 之后、视觉上跑到页脚下面，
>   现在 footer 统一放到最后、nav 补订阅入口；**删掉 3.9.21「最终选清釉」过时预览节**
>   （和同页 3.9.23「明朗七色」自相矛盾），改在 3.9.23 节里一句注明已被取代；
>   orb SVG 重画成白球电蓝实心 + 绿球喇叭，跟新配色一致。
> - **使用说明.md（给长辈的）**：从「一直有一个小球、只会两件事」改成两个球、
>   三句话；补绿球怎么用、两个开关在哪、球找不到/太透明怎么办、诊断日志、
>   以及订阅与直链更新方式。这是最要命的一处 —— 说明书跟实际界面不符。
> - **docs/privacy.md**：补整段「复制的内容呢」，写清剪贴板只在本机交给 TTS、
>   不写文件不进日志、跳过验证码/过短/纯数字、两个开关默认值、Android 10+ 限制；
>   补诊断日志可查看/复制/导出/清空。
> - **SECURITY.md**：修掉已失效的 `kanqing-<版本>.apk`，换成 `kandeqing-v<版本>.apk`
>   + 固定签名 SHA-256 指纹 + 两条官方固定直链；版本支持表写明当前 3.9.23。
> - **docs/开发者.md**：工程结构表从 10 个类补到 20 个（ClipBall* / ClipReader /
>   BallArt / Ui / Theme / Log / 预览类）；自检表补 `verify_aoci` / `verify_pages`；
>   构建段补拼音命名、全历史订阅源、清缓存；新增「认知层与页面维护」章节。
> - **docs/推广素材.md / promo/下载页.html**：一句话定位、中英短帖长帖、
>   统一锚文本全部改成双球；下载页补绿球一行，按钮改 raw 固定直链，
>   隐私块补「复制的内容」；推广素材补一条 3.9.23 可直接发的更新帖。
> - **CONTRIBUTING / Issue / PR 模板**：补 `aoci_sync.py --refresh`、
>   `verify_pages.py`、绿球与自动朗读的复现勾选项；修「只有两个动作」的旧设计约束表述。
> - **app/src/main/res/values/strings.xml**：`acc_desc`（系统无障碍设置页里给用户看的
>   那句描述）补上两个球与绿喇叭球。
>
> **更关键的是加了机制，不是只改这一次**：新增 `verify_pages.py`，从
> `app/build.gradle` 读当前版本号，逐页校验 14 个对外文件的现状关键词、
> 禁止残留旧口径、落地页主按钮必须是 raw、footer 必须在最后、订阅/直链口径一致、
> 仓库简介声明齐全，并纳入 `verify_all.py` 三轮 + CI 构建前一步。
> 以后发新版只改版本号，门禁就会**点名哪一页没跟上**，不会再出现页面原地踏步。
> AOCI Code 卷同步补 `verify_pages.py` / `docs/repo-meta.json` 两条 Entry，
> Baseline 从 71 扩到 73 个受管文件。
>
> 全部 10 套自检三轮全绿，CI 真编译通过。安装包字节、签名、Release 资产、
> 订阅源内容均未变；GitHub Pages 显式重启。
>
> **门禁有效性实测**：第一版 `verify_pages.py` 只查「页面里有没有当前版本号」，
> 故意把 README 版本徽章改回 3.9.20 时没拦住（别处还写着 3.9.23）。
> 于是补上 `c_stale_version`：扫描徽章 / 当前版本 / versionCode / verified /
> 实测已是 / `kandeqing-vX.Y.Z.apk` 六类具体版本标记，任何一处出现旧值就点名。
> 重测：改回 3.9.20 → `FAIL - README.md -> 3.9.20 (应为 3.9.23)`、exit=1；
> 恢复后全绿。这条已随 CI 构建前一步生效。

> **项目文件更新 · 接入 AOCI-CODE 认知层（不重出包，版本仍 3.9.23）**
>
> 新增随 Git 受管、但**不进 APK** 的项目配套文件：`aoci.txt`（Root）、
> `aoci.meta.txt`（Meta）、`aoci.code.txt`（Code 卷，71 条 FRAS Entry）、
> `AGENTS.md`（官方托管区块 + 本项目红线）、`.aoci/baseline.json` /
> `config.json` / `curation.json` / `.gitignore`、`.gitattributes`、
> `docs/aoci.md`、`tools/aoci_cognition.py`、`tools/aoci_sync.py`、
> `tools/aoci_agents_block.txt`、`verify_aoci.py`。
> 每个受管文件一条 F/R/A/S，把这一路踩过的坑写进 S 字段（球心恒等触点、
> 不透明度真不透明、抓字只做减法、控件不许被裁、诊断日志在第四选项卡、
> 订阅源全历史多条目、零 INTERNET 权限、固定签名、预览图代码自绘）。
> `.aoci/baseline.json` 绑定 71 个受管文件的 SHA-256；`tools/aoci_sync.py --check`
> + `verify_aoci.py` 纳入 `verify_all.py` 三轮，并加进 CI 构建前一步，
> 于是「改了源码没更新认知」会在提交前被挡住 —— 这就是「受管」。
> CI 自动产物（`apk/**`、`docs/feed.*`、`docs/subscribe.*`、`docs/preview/`、
> `CHANGELOG.md`、`build.log`）明确排除，避免永久漂移。
> 如实说明：沙盒下载不到官方二进制（Release 下载域 403、无 Go 工具链），
> 静态资产按官方 `cognition-volumes/v1` + `object-fras/v2` 契约撰写、
> Baseline 按源码原始字节生成，**未跑过官方 `init` / `scan`**；
> 在装有 CLI 的机器上 `aoci --repo . init --agent <host>` 即可接管，
> **已有索引的仓库禁止再跑 `scan`**。

## 3.9.23 · 明朗配色 + 不透明度修好 + 安装包统一拼音命名（versionCode 53）

**① 不透明度调到 100% 还是透明的 —— 是代码写死的，不是错觉。**
`BallArt.draw()` 旧版实心球用径向渐变：中心 `0.90f × alpha`，
`0.72r` 起衰减到 `0.46`，`0.90r~1r` 一路到 0。所以 alpha=1 时球心最多
90% 不透明，外圈 28% 半径是半透明、最外 10% 完全透明。滑块叫「不透明度」
但永远到不了 100%。这版改成「实心盘 + 短柔边」：`0~0.80r` 用完整 `alpha`
（100% 即 255，完全不透明），只有 `0.80~0.94r` 做短过渡抗锯齿。

**② 颜色沉闷、不醒目**：3.9.21「清釉」七色是低饱和莫兰迪
（月白 `#F4F7FA` / 霁蓝 `#6FA8CF` / 青瓷 `#79C2AE` / 麦金 `#E0B873` /
藕红 `#E08E86` / 鸢尾 `#9C90D8` / 岩青 `#6E8B9B`），全发灰。换成「明朗」
高饱和七色：雪白 `#FFFFFF` / 电蓝 `#1E7BFF` / 翠绿 `#00C48C` /
琥珀 `#FFA51F` / 珊瑚 `#FF5A5F` / 亮紫 `#A855F7` / 青碧 `#00B8D4`。
`edgeOf()` 按球色亮度自动选深 `#25303C` 或白描边，亮球深边、暗球白边，
浅色深色壁纸都能一眼找到；实心盘先画对比色底盘再画球色盘，露出约 7% 描边。
朗读空心环加对比底环；两条竖线与等待转圈小点改成「球色填充 + 深色描边」
双保险（这是逐张看预览图后改掉的：原本浅壁纸上白色竖线/点会消失）。
复制朗读绿球提亮到 `#00B578` / `#00966A` 并加白边；主题强调色跟随新球色
（深 `#1E7BFF` / 浅 `#2F6BFF` / 成功 `#00B578`）。

**画出来看过**：先出「改前 / A 明朗 / B 霓虹 / C 糖果」四套候选在浅深壁纸上的
对照，看到改前那排几乎看不见、B 的荧绿冰青在浅底发飘、C 的宝蓝朱红偏闷，
选 A；再出改前/改后定稿图，发现朗读态竖线在浅壁纸上发白，改成双色后重出。
两张图都在 `docs/preview/` 并挂到 Pages。

**③ 安装包文件名统一**：以后一律 `apk/kandeqing-v<版本>.apk`
（例 `kandeqing-v3.9.23.apk`），Release 资产同名；仓库 39 个历史包同步
改拼音名（只改名、字节与签名不变），`tools/make_feed.py` 改扫
`kandeqing-v*.apk`，订阅源每条的标题、附件名、URL 末段都是
`kandeqing-vX.Y.Z.apk` —— 下载器里不再全都叫同一个名字。
`apk/kandeqing-latest.apk` 保留作「永远最新」固定直链，不单独列条目。
注意：历史中文名直链（`apk/看得清-3.9.x.apk` 等）本次后失效，
订阅源与文档已全部指向新路径。

**其余不动**：抓字、放大、球心对齐触点、四态形态、剪贴板链路、两个独立球、
TTS、诊断日志、UI 层级。`verify_all` 8 套三轮全绿（新增配色 / 不透明度 /
对比描边 / 拼音命名断言），CI 真编译通过，versionCode 53，固定签名不变。

# 更新记录

> 只想装来用：看 [README](README.md) 和 [给长辈的图文说明](使用说明.md)。
> 本文是逐版本的详细改动记录，给开发者和需要回退版本的人看。
> 下载：[最新版](https://github.com/zjh1934/kandeqing/releases/latest) · [历史安装包](apk/)

> **3.9.21 订阅修订（同版本，不重出包）**：`releases.atom` 的每条 entry 链接是
> `releases/tag/vX.Y.Z` 网页（`text/html`），不是 APK；下载器订阅它会拿到 HTML
> 页面并报「server returned HTML page」。仓库新增不重定向的固定文件
> `apk/kandeqing-latest.apk`，CI 每次发版同步覆盖，直链为
> `https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk`
> （备用 jsDelivr 镜像）。README / 英文 README / 落地页主下载按钮 / Release 说明
> 全部改成文件直链，并把「版本通知」与「安装包下载」分开写清。安装包字节没变、
> 版本号没升，签名不变。

> **3.9.21 订阅二次修订**：`releases.atom` 与 GitHub raw / jsDelivr 都不该被当作
> 下载器里的「订阅地址」填 —— Atom 返回 HTML 页面（截图里的报错），raw 域在国内
> 移动端偶发超时。新增 **GitHub Pages 托管**的固定直链
> `https://zjh1934.github.io/kandeqing/kandeqing-latest.apk`（`docs/` 下同一份
> APK，不重定向、不返回 HTML、链接永不变），CI 每次发版同时同步 `apk/` 与
> `docs/` 两份。中文 / 英文 README、落地页主按钮与订阅说明、Release 说明主推链接
> 全部改为 Pages 直链，raw 与 jsDelivr 降为备用。安装包字节与版本号未变。

> **3.9.21 订阅三次修订（这次才对）**：截图里那个框写的是
> 「订阅链接（RSS 2.0 / Atom / JSON Feed）」——它要的是 **feed 文档**，不是 APK
> 文件直链。前两轮给的 `releases.atom` 条目指向 Release 网页、给的
> `kandeqing-latest.apk` 是二进制文件，填进这个框都不对。新增自建订阅源
> `docs/subscribe.atom`（Atom）与 `docs/subscribe.json`（JSON Feed），由
> jsDelivr 托管，条目的 `enclosure` / `attachments` 直指
> `cdn.jsdelivr.net/.../apk/kandeqing-latest.apk`（真 APK），CI 每次发版自动
> 重生成版本、大小、SHA256。实测 feed 返回 `application/atom+xml` /
> `application/json`。README / 英文 README / 落地页 / Release 说明把
> 「订阅源」与「文件直链」分成两类写清。安装包字节与版本号未变。

> **3.9.22 订阅源修订（同版本，不重出包）**：之前 `subscribe.atom` /
> `subscribe.json` 每次发版都**覆盖成单条目**，订阅里永远只有 1 个包。
> 改成扫描仓库 `apk/` 全部历史安装包生成多条目 feed：目前 **39 个版本**
> （球球 2.0 → 3.9.22），按语义版本倒序，最新在最前；每条带版本、大小、
> SHA256、发布时间，`enclosure` / `attachments` 直指**该版本**的 APK 文件
> （jsDelivr 中文路径 URL 编码，实测 200 + `PK` 头，含最老的 `球球-2.0.apk`），
> 不含任何 HTML 网页链接。CI 每次发版追加一条、旧版本不删；`kandeqing-latest.apk`
> 作为「永远最新」别名不重复列条目。中英 README 与落地页同步说明。
> 安装包字节、版本号、签名均未变。
>
> **再补一条（CDN 缓存）**：`docs/subscribe.atom` / `subscribe.json` 这两个旧路径
> 在 jsDelivr 边缘节点的缓存仍是早期单条目版本（实测仍返回 1338 B / 1 条），
> 而 purge 接口在本环境被网络策略挡住。因此订阅源同时输出到全新路径
> `docs/feed.atom` / `docs/feed.json`（无历史缓存，实测立即返回 39 条），
> README / 英文 README / 落地页 / Release 说明主推链接全部换成新路径，
> 旧路径保留同内容兼容、缓存过期后自然一致。CI 每次发版同时维护四个文件。
>
> 顺带实测出第二个 CDN 坑：`apk/kandeqing-latest.apk` 是**同名覆盖**，jsDelivr
> 边缘仍返回 3.9.21（656835 B），而 raw 与版本化路径都已是 3.9.22（660930 B）。
> 文档主推直链改回 raw，并写明「要指定版本就从订阅里选对应条目」（版本化路径
> 天然无缓存）；jsDelivr 同名直链降为备用并标注可能滞后一版。安装包未重出。

## 3.9.22 · 调节控件接回 + 诊断日志归位（versionCode 52）

**为什么「不透明度」「发音人」全都不管用了**：拿 3.9.20（`595b9d86`）与
3.9.21 逐文件 diff，12 条「控件 → 回调 → 存值 → 生效」链路**回调一行没删**。
坏在 3.9.21 为了「一屏看完」把 `ROW_SLIDER` 56→48、`ROW_SELECT` 48→44，
而 `Ui.sliderRow()` 与 `Ui.SelectRow` 的主行仍用 `rowLp()` 的**固定行高**：
滑块行内容 = padding 4 + 文字约 20 + SeekBar 30 = 54dp 塞进 48dp，
底部被 LinearLayout 裁掉；下拉主行 44dp 也压到文字与箭头贴边。
结果就是手指按在滑块/下拉上没反应 —— 不是电路断，是**控件被裁没了**。

**逐条核对（12 条，通 / 断）**

| 控件 | 回调 | 存值 → 生效 | 结论 |
|---|---|---|---|
| 语速 / 音调 | `OnValue` | `setRate/setPitch` → `speak()` 读 | 通，但被裁 |
| 倍率 / 触发时长 | `OnValue` | `setScale/setHoldMs` → 预览/服务 | 通，但被裁 |
| 大小 / 不透明度 / 闲置时 | `OnValue` | `setSizeDp/setAlpha/setIdleAlpha` → `ComboService.refresh()` → `ball.applyPrefs()` | 通，但被裁 |
| 读多少 / 语音引擎 / 音色 | `OnSelected` | `setReadScope` / `saveEngine+rebind` / `saveVoice+applyVoice` | 通，但被裁 |
| 复制朗读 / 自动朗读 | `OnToggle` | `Prefs` → `refresh()` | 通 |
| 贴边 / 震动 / 放大跟随 | `OnToggle` | `Prefs` → `Haptics/refresh()` | 通 |
| 颜色 chips / 主题 segment | `Runnable` / `OnValue` | `Prefs` → `Theme.apply` | 通 |

**这版改的**
- `Ui.sliderRow()` 外层改 `WRAP_CONTENT` + `setMinimumHeight(ROW_SLIDER)`，
  SeekBar 给足 36dp、补 4dp 下内边距；`Ui.SelectRow` 主行同样改
  `WRAP_CONTENT` + 最小高度。**层级收紧的视觉全部保留，只是不再裁内容。**
- 音色链加固：`onResume` 每次回前台且引擎 ready 就 `reloadVoices()`；
  `voices` 为空不再静默 return；选中即 `applyVoice()` 并给「已切换音色 /
  这个音色当前引擎用不了」可见反馈，选同一项也重新应用。
- 新增 `Ui.smallButton()` 供日志区用。

**诊断日志归位**：早期提交 `7ab4511ce` 里「更多」页有折叠二级入口
`logSection()`（复制 / 导出 / 刷新 / 显示全部 / 清空），后来在重做界面时被删掉，
`Log.java` 的 `recent/content/export/clear/exportTo` 一直都在，只是没人调。
这版按现有 `Ui` 件把它接回**第四选项卡**的「诊断与日志」组：点「查看诊断日志」
展开，接 `Log.recent()` 渲染最多 8 条（可切全部 60 条）、`Log.content()` 复制、
`Log.export()` 导出、`Log.clear()` 清空，并写明「只记手势、状态、错误和字数，
不记你读的内容」。

**其余不动**：清釉七色、绿球、白球描边、抓字、放大、球心对齐触点、四态形态、
剪贴板链路、两个独立球、TTS、订阅源。

`verify_ui.py` 新增 4 条断言（滑块不裁 / 下拉不裁 / 第四页日志接线 / 音色接线），
`verify_all` 8 套三轮全绿。versionCode 52 可覆盖升级，固定签名不变。

## 3.9.21 · 配色重做 + UI 层级优化（versionCode 51）

**只动外观与层级，功能一行没改。** 按「先画出来看、看到不合适就改」的要求，
用代码自绘了 4 张预览（改前配色 / 三套候选 / UI 改前改后 / 定稿），逐张看完修了
两轮：第一版把第 8 个绿球裁出画布、三套候选被渐变洗白到几乎一样、改前屏没画出
「要滚动」却标了要滚动 —— 都改掉后才定稿。预览是代码自绘示意，不是真机截图。

**配色**：旧色板（纯白 / 雾蓝 / 松绿 / 蜜金 / 陶红 / 薰紫 / 石板）明度饱和度不齐、
灰调偏脏，纯白球在浅色壁纸上几乎看不见。换成统一明度区间的「清釉」七色：
月白 `#F4F7FA`、霁蓝 `#6FA8CF`、青瓷 `#79C2AE`、麦金 `#E0B873`、藕红 `#E08E86`、
鸢尾 `#9C90D8`、岩青 `#6E8B9B`。复制朗读绿球 `#0F7A4F` → `#1E8A68`，
朗读态 `#166A50`，形状仍是点读那颗喇叭球。主题强调色跟着球色统一：
深色 `#6FA8CF`、浅色 `#3F6FA8`（原 `#4AA8FF` / `#2F6BFF` 太刺眼），
成功色改成绿球同族 `#1E8A68`。`BallArt` 给高亮球加一圈浅描边，解决白球消失。
色板 index 不变，老用户已选的颜色位置照旧，无需迁移。

**UI 层级**：行高 48→40（滑块 56→48）、组距 12→8、卡片圆角 14→12、
组标题 13→12sp 且降到 `TEXT_2`（色条 3→2dp）、行正文 14→13sp、说明 12→11sp。
分组标题不再是第二视觉焦点，**主开关卡片是唯一强调**（唯一 52dp 行）。
剪贴板那段四行长说明压成一行，「试听一句」并入「声音」卡片最后一行，
不再独占一块 —— 「朗读」页一屏看完。主开关、四态球、抓字、放大、TTS、
剪贴板链路全部没动。

**订阅**：Release 仍每次上传固定名 `kandeqing-latest.apk`；Atom 与固定直链见
README。GitHub Pages 随本次推送重新部署。

`verify_ui.py` 新增：色板 7 色 / 主题两端强调色 / 层级常量 / 字号 / 白球描边 /
试听归组 / 版本号 / 订阅资产名，两遍全绿。`verify_all` 8 套三轮全绿。
versionCode 51 可覆盖升级，固定签名不变。

## 3.9.20 · 复制朗读真正能读到：补回剪贴板变化监听（versionCode 50）

**为什么 3.9.19 的「复制后自动朗读」像空壳**：逐行重读
[DLWangSan/tapread](https://github.com/DLWangSan/tapread) 的无障碍服务源码，
发现它的 `onServiceConnected()` 里**注册了 `addPrimaryClipChangedListener`**，
`clipboardListener` → `scheduleClipboardRead("clip-listener", 80)` →
`readClipboardRaw()`；复制动作事件只是**第二通道**。我上一版把整条 listener
删了，只靠 `TYPE_VIEW_CLICKED` 里认「复制/copy」字样、或 Announcement 里认
「已复制」。问题是长按菜单、WebView 内复制、分享菜单、多数 App 的复制按钮
**根本不发这种可识别事件** → `clipAutoTask` 从不被 post → 自动读静默无反应。
不是检测不到剪贴板，是**压根没去检测**。

这版照点读补齐三条：

1. **剪贴板变化监听回归**：`ClipReader.registerClipListener()` 在服务连接时
   注册，回调切主线程触发 `clipAutoTask`（80ms）；`release()` 成对注销。
   复制动作事件保留为第二通道，两通道按点读 `scheduleClipboardRead` 的
   80ms 让位规则去重，不会重复念。
2. **读取从两级改成三级**：直接 `getPrimaryClip()` → 绿球窗口临时摘掉
   `FLAG_NOT_FOCUSABLE` + `requestFocus()` + 40ms 后读（点读
   `OverlayService.withFocusForClipboard` 原做法，焦点生效慢于第一帧的 ROM
   靠这 40ms 兜底）→ 仍读不到再上 1×1 `TYPE_ACCESSIBILITY_OVERLAY` 焦点窗
   80ms 读。手动点绿球走完整三级，自动读走第 1、3 级。
3. **失败不再静默**：自动读确实由复制动作触发、但系统不肯给内容时，
   60 秒节流提示「自动读没取到，点一下绿色球就能听」，不再黑盒。

**如实交代平台边界**（官方 `ClipboardManager` JavaDoc + AOSP `ClipboardService`
+ Android 10 安全增强说明）：`getPrimaryClip()` 没有清单权限；Android 10 起
**只有默认输入法或当前拥有输入焦点的应用能读**，前台服务、悬浮窗、常驻无障碍
服务本身都不是豁免。所以「复制后自动朗读」在 10+ 上是 **best-effort**：
点读自己也把「复制后点悬浮球」当作 10+ 默认用法，「无障碍复制即读」只是可选项。
界面文案已改成这个口径，不再暗示自动读万能。**最稳的用法始终是复制后点绿球。**

**双击**：3.9.19 起就已删除，本版同样没有双击。如果你还在试双击，装的是
3.9.18 或更旧；装 3.9.20 后是白球 + 绿球两个独立球。

**订阅**：Release 现在额外上传一份固定名 `kandeqing-latest.apk`，配合
`releases.atom`，下载器里订阅后每次发版链接不变。

其余不动：两个球独立窗口/拖动/位置、抓字、放大、球心对齐触点、四态形态、
共用一套 TTS、日志只记字数不记正文、零网络权限。`verify_clipboard.py` 补
4 条断言（监听成对、双通道去重、三级读取、失败可见）；`verify_all` 7 套三轮全绿。
versionCode 50 可覆盖升级，固定签名不变。

## 3.9.19 · 复制朗读：两个独立悬浮球（versionCode 49）

**3.9.18 作废**：那一版用「双击球读剪贴板」+ 后台 `OnPrimaryClipChangedListener`
自动读，两处都错 —— 双击和单击抢手势；更致命的是 Android 10 起系统不允许
后台应用读剪贴板，后台 Service 根本收不到有效内容，等于功能没实现；也没处理
权限与焦点。这版照开源项目 [DLWangSan/tapread（点读）](https://github.com/DLWangSan/tapread)
(MIT) 的实现重做，逐文件读过它的 11 个 Kotlin 源码、Manifest、无障碍配置和全部 res。

**不要双击了，改成两个球。** 「朗读」页「剪贴板」分组里，开关从
「双击球读剪贴板」换成 **「复制朗读」（默认开）**：打开后屏幕上多一个
**绿色喇叭球**，和原来的白球**完全独立** —— 各自的 WindowManager 窗口、
各自的拖动、各自记位置，互不抢手势：

| 球 | 管什么 |
|---|---|
| 白球（原） | 按住放大 · 点一下选字朗读 · 朗读中点一下停止 |
| 绿球（新） | 复制文字后点一下念 · 朗读中再点一下停止 |

绿球外观抄点读：`#0F7A4F` 实心圆 + 白色喇叭矢量（48dp 容器 / 44dp 球），
朗读中变深绿 `#0A5A3A`。原来的白球、四态形态、抓字、放大、球心对齐触点、
TTS 一行没动。

**剪贴板检测与权限，这次按平台规则来**（官方契约 + AOSP）：
`getPrimaryClip()` 没有清单权限，但 **Android 10（API 29）起只有默认输入法
或当前拥有输入焦点的应用能读**，前台服务、悬浮窗、常驻无障碍服务本身都不算
有焦点，`OnPrimaryClipChangedListener` 在后台回调了也读不到内容。所以：
- 绿球点击时走 `ClipReader.readOnce()`：先直接读；读不到就临时加一个
  **1×1 `TYPE_ACCESSIBILITY_OVERLAY` 焦点窗**、`requestFocus()`、80ms 后读、
  随即移除 —— 这是点读无障碍服务里的原版做法（`readViaAccessibilityOverlay`）。
- **不再注册任何后台剪贴板监听**，删掉 3.9.18 那套 `clipMgr/clipListener`。
- 我们用的是无障碍窗口，本来就不需要 `SYSTEM_ALERT_WINDOW`；Manifest
  没新增 `INTERNET` / `READ_CLIPBOARD` / `WRITE_CLIPBOARD`。
- Android 13 起系统自己弹的「已读取剪贴板」提示是系统行为，无公开 API 可关，
  界面文案里写明了。

**「复制后自动朗读」开关（默认关）** 这次也做对了：不再靠后台轮询，改成
**无障碍复制事件驱动** —— 监听 `TYPE_VIEW_CLICKED` 里点了「复制/拷贝/copy」
节点（含 viewId 含 `copy` 与子节点兜底），或 `TYPE_NOTIFICATION_STATE_CHANGED` /
`TYPE_ANNOUNCEMENT` 里的「已复制 / 复制成功 / copied」反馈，延迟 280ms / 120ms
后再读，避免选中文字只弹出菜单时误读上一次内容。之后：服务连接 200ms 记一次
基线（不念旧内容）→ 内容未变跳过 → `TextCleaner` 等价过滤（少于 2 字、
超过 4000 字、验证码 `验证码：123456`、纯 4–8 位数字）→ 1200ms 内同内容去重
→ 才交给 TTS。App 自己复制的分享文案和微信号按 clip label 过滤，不会自己念自己。
放大 / 选字 / 朗读 / 等待中自动读一律让路，不打断主动点字。

两个球共用同一套 `TtsManager` 和同一个 `speakNow()`，没有第二套朗读状态机；
剪贴板内容只在本地交给语音引擎，日志只记字数、不记正文，零网络权限不变。

**已知边界**：Android 10+ 焦点窗读取依赖系统是否授予无障碍窗口焦点，个别 ROM
仍可能取不到（这时提示「读不到剪贴板，可能受系统限制」）；Android 13+ 的系统
提示无法抑制。沙盒没有 Android 运行时，这两点只能真机验。

`verify_clipboard.py` 重写：14 条断言覆盖双球独立、零双击残留、焦点读取路径、
复制事件驱动、过滤与去重、隐私边界、单一 TTS；`verify_all` 7 套三轮全绿。
versionCode 49 可覆盖升级，固定签名不变。

## 3.9.18 · 剪贴板朗读：双击球 / 复制后自动读（versionCode 48，已作废）

以 GitHub `main` 的 3.9.17 源码为基线，只加剪贴板这一条链路，抓字、放大、
球定位、四态形态、TTS、UI 其余部分一行没动。

**双击悬浮球读剪贴板**：`BallController` 在抬手时用系统双击超时
（`ViewConfiguration.getDoubleTapTimeout()`，通常 300ms）和两倍触摸容差判定
双击；判定成立回调 `onDoubleTap()`，不触发第二次单击，也不会给单击加任何等待。
开关「双击球读剪贴板」在「朗读」页的「剪贴板」分组，**默认开**。

第一次点球仍照旧进入选字态（此时还没开始念），双击的第二次会把这次选字
作废、收掉覆盖层，改读剪贴板 —— 所以单击零延迟，双击也不会叠音。开关关掉时
双击退回原来的「再点一下取消选字」行为。

**复制后自动朗读**：服务连接后注册 `OnPrimaryClipChangedListener`，新内容与
上一条不同、且不在放大/选字/朗读/等待中才念，不打断你主动点字；内容相同不重复念。
开关「复制后自动朗读」在同一分组，**默认关**（复制密码、验证码时不会被念出来，
想用再开）。两个开关都即时生效，不用重启服务。

**隐私**：剪贴板内容只在本地传给 TTS，日志只记字数，不记正文；App 自己写入的
分享文案和微信号按 clip label 过滤，不会自己念自己。零网络权限不变。

**已知限制**：Android 10 起系统限制后台应用读剪贴板，部分 ROM 上服务可能取不到
内容（这时提示「读不到剪贴板，可能受系统限制」）；Android 13 起系统自己会弹
「已读取剪贴板」提示，属系统行为。这两点要真机验，沙盒跑不了 Android 运行时。

新增 `verify_clipboard.py`（默认值、双击窗口、自动朗读不打断、日志不记正文、
自写过滤），`verify_all.py` 共 7 套三轮全绿。versionCode 48 可覆盖升级，固定签名不变。

## 3.9.17 · 按住放大：球心 = 触点（versionCode 47）

从 3.9.11 起，我给这一件事加了原点差测量、偏心量扣减、相对直写、
坐标换算，越堆越厚，球还是不在手指下面。这版全删了。

放大态（按住、移动、松手）三处都只有同一行：

```
lp.x = fx - lp.width / 2f;
lp.y = fy - lp.height / 2f;
```

球中心在 lp 坐标系里就是 `lp + 半宽`，所以上式等于触点。
这一式里没有第二个量：不测原点差、不扣偏心量、不猜状态栏、
不猜 ROM、不猜窗口会不会被放大。用户从一开始说的就是这个。

删掉：`grabDx/grabDy` 两个字段、DOWN 里的偏心量计算、holdTask 里的
`offsetX -= grabDx`、放大态与松手处的 `fx - offsetX`。

**没动**：闲置拖球仍是保持按下偏移（`fx - offsetX`，本来就是对的）、
3.9.16 的四种球形态、3.9.14 换回的球球版抓字骨架、TTS、状态机、
放大中心、主题、Logo。

`verify_ball.py` 改成静态断言「放大态不许再出现任何补偿符号」，
加球心恒等触点的数值用例与反向用例（带 offset 的旧写法必被测出偏差）。
`verify_all` 6 suite 三轮全绿。

## 3.9.16 · 四种状态按用户说的改回（versionCode 46）

3.9.15 把状态理解反了：做成了「闲置空心 / 控制实心 / 读空心」，
还把朗读态那两条竖线删了。这版原样按用户给的来：

| 什么时候 | 球长什么样 |
|---|---|
| 闲置 | **实心球** |
| 点一下（进选字） | **空心柔边环**，球心透明 |
| 还没读出来 | 空心环 + 环内 8 个小点**转圈** |
| 朗读中 | **空心环 + 两条同色竖线** |
| 按住球放大 | 保持实心 |

`BallArt.shape()` 精确映射：`ST_NORMAL / ST_ACTIVE / ST_DOUBLE / ST_PAN / ST_IDLE → 1`（实心）、
`ST_SPEAKING → 2`（空心环 + 竖线）、`ST_PICKING / ST_LOADING → 0`（空心环）。
恢复 `drawRoundRect` 两条竖线与 `shape == 2` 时更亮的环；加载态转圈点本来就在，保留。
颜色页三态预览标签同步改成「闲置 · 实心 / 点一下 · 空心 / 朗读中 · 空心加竖线」。

**坐标一行没动。** 3.9.15 已经做到「球中心 = 触点」：按下时记偏心量、放大时扣掉，
之后 `lp = f − offset` 一路跟着手走，不测原点差、不猜状态栏、不猜 ROM。
本版只把 `holdTask` 与 `placeBallAtFinger` 里两大段推导注释压成一句人话，
Java 逻辑零改动 —— 用户说得对，这事儿本来就该这么简单。

`verify_ball.py` 的形态断言改为**解析 `shape()` 源码逐态比对返回值**，
不再靠字符串蒙混；数值零偏差用例（两种窗口模型 / D=0~168 / δ0=±45 / 倍率 1~8）保留。
`verify_all` 6 suite 三轮全绿。抓字仍是 3.9.14 换回的球球版骨架，一行没动。

## 3.9.15 · 偏移根治 + 控制实心 / 读空心（versionCode 45）

### 1. 偏移：不再测量任何原点差

前四版都在跟同一个未知量较劲：

| 版本 | 写法 | 真机表现 |
|---|---|---|
| 3.9.11 | `lp = f − 半宽` | 固定向下偏（缺 D） |
| 3.9.12 | `lp = f − offset`（保持按下偏移） | 有时向上、有时左右（差 δ0） |
| 3.9.13 | 绝对 + `getLocationOnScreen` 测 D | 固定向上偏半个手指（D 测大了） |
| 3.9.14 | 绝对 + `raw − local` 反推 D | 仍偏 |

**根因**：`D`（lp 坐标系原点相对 `getRawX/Y` 的差）根本不需要被测量。
按下时 `offset = downRaw − lp = D + 半宽 + δ0`，`D` 已经**实测隐含**在里面了；
只要把「手指按在球的哪一侧」这个偏心量 δ0 扣掉，相对直写就同时满足两件事：

```
offset -= δ0                       // δ0 = e.getX() − 半宽，纯 View 内部坐标
lp = f − offset                    // 窗口不被放大：显示中心 = D + lp + 半宽 = f
                                   // 窗口随放大  ：显示中心 = S/2 + s·(D + lp + 半宽 − K) = f
```

δ0 用 `MotionEvent.getX()/getY()` 减半宽得到，**是 View 内部坐标，与状态栏、
ROM 装饰、系统放大变换全都无关**，也是这套里唯一需要直接信的量。
`originDx/originDy` 两个字段、`getLocationOnScreen`、`raw − local` 反推全部删除。

`verify_ball.py` 数值断言：两种窗口模型、D=0/72/100/120/168、δ0=0/±20/±35/±40/±45、
倍率 1/1.5/2/3/5/8、屏幕 7 个高度，**偏差恒为 0**；并带一条反向用例，
故意不扣 δ0 时必须被测出偏差，防止以后又把关键那行删了。

闲置拖球仍是「保持按下偏移」（本来就是对的）；松手落位与放大期间同一公式，不跳。

### 2. 外观：控制实心，读空心

- **控制**（按下 / 拖球 / 放大 / 选字）→ 实心球。原来**拖球时球还是空心环**，
  现在 `ACTION_DOWN` 就设 `ST_ACTIVE`，手离开球退回常态；恢复动作排在
  `cb.onTap()` 之前，轻点进选字态不会被冲掉
- **朗读中** → 纯空心柔边环，球心透明，**删掉原来那两条同色竖线**
- 加载态仍是环内转圈点；闲置淡出不变
- 颜色选择页三态预览同步改成「闲置淡环 / 控制中 · 实心 / 朗读中 · 空心」，
  闲置那格刻意画淡，才和朗读空心环分得开

`BallArt.shape()` 从三种形态收敛到两种，删掉 shape 2 分支与竖线绘制代码。

### 没动

3.9.14 换回的球球版抓字骨架、`TextLayout`、`ComboService` 状态机、
`TtsManager`、放大中心 `getRealMetrics`、主题、3.6 蓝球 Logo。
`verify_all` 增至 6 个 suite，三轮全绿。

## 3.9.14 · 抓字换回球球版骨架 + 球不再固定向上偏（versionCode 44）

### 1. 抓字：整份换回球球时期那套

按你的要求，把 `TextGrabber.java` 换回 `f49c1ed6f4`（球球 2.0，651 行）的骨架：

- 单趟后序遍历收集文字
- 按窗口层级从上往下，**第一个点得到字的窗口即返回**
- 逐字位置只问**命中那一段**，`nodeText` 只读 `getText` / `contentDescription`
- 两级句读回扫（`。！？；` → `，、：` → 点中的字）
- 主线程之外由 `ComboService` 后台线程包着，链路不变

3.9.5 起一层层堆上去的东西**全部撤掉**：48dp 容差最近段、跨窗口全局比面积、
`visibleSkipped` / `w.hidden` 快照重算、`body` 文本角色、`fillCharStart` 请求上限、
`fallbackStart` 按行估算、`supportsExtraData`。**1010 → 746 行**。

只保留四处必要适配，不往骨架上加层：

| 适配 | 为什么不能省 |
|---|---|
| `isChrome` 用 `TYPE_SYSTEM` | 球球版写了不存在的 `TYPE_STATUS_BAR` / `TYPE_MAGNIFICATION_OVERLAY`，compileSdk 30 编译不过（2.6 已修） |
| `joinBelow` 用 `bottom <= y` | 用 `top < y` 会把点击点所在那一段整个漏掉（2.6 已修） |
| `MAX_SEG=2000` **只截收录不截遍历** + 不再硬丢 `isVisibleToUser()` 误报节点 | 球球版把预算放在 `walk` 入口、可见性直接 `return false`，长列表后半段和 ROM 误报时**整棵子树收不到东西** —— 这两条正是「好多字抓不到」的大头 |
| 读多少 / 放大态断言 / hint·tooltip·state·paneTitle | 读多少是你 3.9.4 要的；放大断言是官方契约；四个文本字段用**类加载时缓存的 Method**补读，热路径不重复 `getMethod`，为的是抓得更多 |

`TextLayout.java` 保持当前版（Node 有 5 参构造，球球版可直接用），
`ComboService` 一行没动。

### 2. 球固定向上偏半个手指

3.9.13 用 `view.getLocationOnScreen()` 反推 lp 原点差。
它对 `TYPE_ACCESSIBILITY_OVERLAY` 会**把系统装饰一并算进去**，测出的值偏大，
补偿过度 —— 真机上就是按住后球固定向上偏约半个手指。

改用**同一次 MotionEvent** 的 `getRawX/Y() − getX/Y()` 反推 view 左上角的
raw 坐标，再减 `lp.x/y` 得原点差。raw 与 local 同源于系统同一次坐标变换，
不会多算，也不猜状态栏高度、不猜 ROM；旋转后下一次按下自动重测。
`getLocationOnScreen` 整套删掉。放大态仍是「球中心对齐手指 + 原点补偿」，
闲置拖球仍是「保持按下偏移」，两者互不干扰。

只改 `BallController.java`、`TextGrabber.java`、`verify_grabber.py`（同步换成球球版镜像）。
放大中心、状态机、TTS、UI、主题、3.6 蓝球 Logo 一行没动。
`verify_all` 5 suite 三轮全绿。

## 3.9.13 · 放大时球「有时向上、有时左右」偏（versionCode 43）

> 3.9.12 方向对了但没做够：固定向下偏没了，变成按球按在哪就往哪偏。

### 根因：放大态不该「保持按下偏移」

3.9.12 把放大态球定位与闲置拖球统一成相对直写 `lp = f − offset`，
`offset` 是按下时手指相对球窗口左上角的偏移。**闲置拖球要保持这个偏移**
（用户按球边缘拖，球不跳），但**放大态要的是球中心贴着手指**。

手指按在球的左上，球中心就在手指右下；按在右下，球中心就在手指左上 ——
每次按的位置不同，偏移方向就不同，正好是「有时向上、有时向左向右」。
倍率下这个偏差还会被乘 s（模拟 δ0=40px、s=3 → 120px）。

3.9.11 的 `lp = f − 半宽` 是中心对齐，方向对，但没扣 lp 原点差 D，
所以固定向下偏 D（倍率下 s·D）。**两版的错各占一半**。

### 修法：中心对齐 + 实测原点补偿

```
lp.x = fx − 宽/2 − originDx;   lp.y = fy − 高/2 − originDy;
```

`originD` 在 `ACTION_DOWN` 时用 `view.getLocationOnScreen()` 与 `lp.x/y`
相减实测 —— 不猜状态栏高度、不猜 ROM 行为；旋转 / 折叠屏展开时重测；
取不到或异常就退回 0。

这一式**两种模型都恒等于手指**：

| 窗口是否随系统放大 | 显示中心 | 代入后 |
|---|---|---|
| 不随 | `lp + D + 半宽` | `fx` |
| 随（倍率 s，中心 K） | `S/2 + s·(lp + D + 半宽 − K)` | `fx` |

`K = fx − (fx − S/2)/s`，D 与 K 在式内抵消。`clampCenter()` 对 raw 范围内的
手指**从不触发**（`K_ideal` 天然落在 `[S/2s, S−S/2s]` 内），数值模拟已验，
所以不用恢复 `screenToContent` 换算，减法成果保留。

模拟覆盖：按偏量 (0,0)/(±40,∓40)/(−35,+30)/(+20,+45)/(−45,−20)、
倍率 1.5/2/3/5/8、屏幕中部/四边/四角/底边，新写法最大偏差 **0 px**；
3.9.11 分别偏 100 / 300 px，3.9.12 偏 40~135 px。

### 没动

闲置拖球 `placeBallKeepOffset`（仍保持按下偏移）、松手用同一公式所以不跳、
`compensate()` 绘制缩放、3.9.11 的放大中心 `getRealMetrics()`、
抓字链路、状态机、TTS、UI、主题、3.6 蓝球 Logo。

只改 `BallController.java`。`verify_all` 5 suite 三轮全绿。

## 3.9.12 · 按住放大后球不在触点上（versionCode 42）

> 3.9.11 改错了地方：那次修的是**放大内容的中心**（`ZoomController.setScreen`），
> 跟**球自己的窗口位置**是两套东西，所以装上还是偏。这回直接修球。

### 根因：绝对坐标写法依赖一个不成立的假设

`BallController.placeBallAtFinger()` 从球球版起一直写死：

```
lp.x = fx - lp.width / 2f;   lp.y = fy - lp.height / 2f;
```

这是把球中心**绝对**对齐手指，前提是 `WindowManager.LayoutParams` 的 x/y 原点
与 `MotionEvent.getRawX/Y()` 完全一致。但 `TYPE_ACCESSIBILITY_OVERLAY` 在不少 ROM 上
以**应用区**为原点（差一个状态栏高度 D），于是球恒定偏 D px。

数值模拟（球边长 144、D=100、倍率任意）：

| 手指 rawY | 绝对写法球显示中心 | 偏移 | 相对写法 | 偏移 |
|---|---:|---:|---:|---:|
| 900 | 1000 | +100 | 900 | 0 |
| 1400 | 1500 | +100 | 1400 | 0 |
| 2200 | 2300 | +100 | 2200 | 0 |

D 取 72 / 100 / 120 / 168 时，绝对写法分别偏 72 / 100 / 120 / 168 px，
**与手指位置、放大倍率都无关**。这也解释了为什么闲置拖球一直是好的：
拖球用的是相对偏移 `fx - offsetX`，D 在相对运动里被抵消了；只有放大态
这条「绝对对齐」路径把 D 暴露出来。从球球版到 3.9.11 一直没根治，就是因为
大家都在调放大中心，没人动球的位置。

### 修法：和闲置拖球共用一套相对直写

放大态球定位改成 `lp.x = fx - offsetX; lp.y = fy - offsetY;`。
**相对位移不需要知道坐标系原点在哪**，任意 D 下偏移恒为 0；而且按住时
手指本来就按在球上，球保持不动就正好在手底下，不会突然跳一下。

顺带做减法：
- 删掉 `placeBallKeepOffset` 里 `screenToContentX/Y` 那半套换算 —— 它与
  `placeBallAtFinger` 对「球窗口会不会被系统放大」的假设**正好相反**。
  且 `ST_DRAG_BALL` 是按下即移动、`holdTask` 已被 remove，`zooming()` 恒 false，
  这半套从球球版起就从未走到过
- 删掉 `dragOffsetCx / dragOffsetCy` 两个字段与 `ACTION_MOVE` 里的计算
- `ACTION_UP` 的 `ST_ZOOMING` 落位也改相对，松手不再弹一下
- `BallController.java`：删掉 2 个死字段、`ACTION_MOVE` 里 8 行换算计算、
  `placeBallKeepOffset` 里 6 行换算分支，3 处绝对写法改相对；
  补了根因注释后文件 592 → 590 行（净减 2 行，逻辑净减约 16 行）

### 没动

`prefs.compensate()` 的绘制缩放语义、放大中心 `refreshZoomScreen()` 的
`getRealMetrics()`（3.9.11 修的内容不动点，是对的）、抓字链路、
状态机、TTS、UI、主题、3.6 蓝球 Logo —— 一行没碰。

`verify_all` 5 suite 三轮全绿。

## 3.9.11 · 自主代码审查：修 3 个真 bug（versionCode 41）

> 本轮把 3.9.10 落地后的全部 Java（17 个约 7000 行）、Manifest、无障碍配置、
> CI 脚本重新读了一遍。**只修 bug、不加功能、不往抓字链路加层**。

### 1. 放大时球不在手指下面（P0，最早那个问题一直没根治）

`MotionEvent.getRawX/Y()` 给的是**物理显示区**坐标（含状态栏 / 导航栏），
而 `BallController.measure()` 用 `getMetrics()` 取**应用区**尺寸，
`ComboService` 又把这个值原样传给 `ZoomController.setScreen()`。

数值模拟（物理高 2400 / 应用区 2280、倍率 3.0）：中部**恒定偏 60px**，
靠底部被 `clampCenter()` 放大到 **200px**。球的窗口位置本身没错，
错的是放大中心的 `S/2`，所以看起来「球不在手指下面」。

修法：`ComboService.refreshZoomScreen()` 单独用 `getRealMetrics()` 给放大用；
**拖球的 `clampX/clampY` 仍用原来的应用区尺寸，一行没动**。
换回物理尺寸后，模拟各位置偏移全部为 0。旋转 / 折叠屏展开那条路径同步改。

### 2. 换语音引擎后音色列表不刷新（P1）

`onEngineReady()` 原来只在 `voices.isEmpty()` 时才 `reloadVoices()`。
切引擎后 `rebind` 完成，列表却还是旧引擎的音色：界面显示旧名字，
保存的 voice 在新引擎里不存在，`applyVoice()` 静默退回中文，用户还以为「已选中」。
改成**无条件刷新**（列表很小，多次回调重建无感）。

### 3. 系统弹窗被当成「用户切走」（P1）

配置是 `typeAllMask`，状态栏下拉 / 通知 / 输入法 / 锁屏都会发
`TYPE_WINDOW_STATE_CHANGED`。旧逻辑只排除自己包名，于是一次通知就作废朗读，
还因为标了「不是用户造成的」弹「这次没读成，再点一下」——用户什么都没做错。
现在识别系统 UI 事件后仍收掉全屏覆盖层（不然系统弹窗点不动），
但**静默退出、不补误导提示**；真正切到别的应用仍保留原提示。

### 复核过、确认不用改的

- `MAX_SEG=2000` 已带 `!touchInside`，只截收录不截遍历（3.9.7 已修）
- `startSpeak` 成功后 `pickTimeout` 虽未显式取消，但 run 里 `state != ST_PICKING` 会直接返回，8 秒后不会打断朗读
- 日志全程只记字数 / 耗时 / 状态，不记读到的任何文字
- `TtsManager.onChunkEnd` 对 `sessionOf(id)==-1` 无条件 `notifyEnd`：这是「球永远卡在两竖」与「偶尔早一帧收尾」之间的显式取舍，**本轮不动**，避免又改乱朗读状态机

只改 `ComboService.java`、`MainActivity.java`、版本与文档。
`TextGrabber` / `BallController` / `ZoomController` / `TtsManager` / UI / 主题 / 3.6 蓝球 Logo 一行没动。
`verify_all` 5 suite 三轮全绿。

## 3.9.10 · 抓字代码做减法：只留一趟遍历（versionCode 40）

> 方向：不再往抓字器上加层。该删的删，以「点了马上出声、点哪读哪、复杂页面也抓得到」为唯一标准。

### 删掉的东西（净减约 110 行）

- **`grabAt()` / `findDeepest()`（两个重载）/ `Best` 类 / `FALLBACK_MAX_WALK=30000` 整套删除。**
  旧版 `grabFrom()` 主路径返回空后，会再 `roots()` 取一次所有窗口、`findDeepest()` 全树重扫，
  且给它单独一套 30000 节点预算。这是「越堆越厚」最典型的一处：
  - 抓不到字时反而要再扫一遍树才告诉用户「这里没读到文字」，**这时候最慢**
  - 它读到的只是**一块文本**：不排序、不切句、不接后续段、不认「读多少」
  - 主路径 `walk()` 已经收了同一棵树，等于同一件事做两遍
- `scanWindows()` 的 `requireVisible` / `allowFallback` 两个参数**永远传 true**（只有一个调用点），删除
- `rectReqTotal` 全局计数与日志里的「逐字请求 K 次」删除，日志简化成「抓字 Nms / M 字」
- `ComboService` 里「grabFrom 内部已经兜过 grabAt」的陈旧注释同步改掉

### 现在一趟扫完就定

`grabFromWindows` → `scanWindows` 一次 `walk`，快照上依次做：
精确命中跨窗口比面积最小 → 48dp 容差最近段 → 点击高度以下续读；
可见性误报用 `w.hidden` 纯数据合并重算，**不重扫树**。

### 明确没动（所以行为不退化）

`MAX_WALK=10000` / `MAX_SEG=2000` 只截收录不截遍历 / `MAX_DEPTH=500`、
`EXTRA_TEXT_GETTERS` 反射缓存、逐字位置每窗口上限 3 次且失败按 y 落行估算、
放大态显式断言、文本按官方语义分角色、两级句读 + 160 字上限、读多少三档、
后台单线程 + 0ms 等待 + 加载转圈 + 失败反馈、`BallController` / `ZoomController` /
`TtsManager` / UI / 主题 / 3.6 蓝球 Logo。

`verify_grabber.py` 同步删除镜像，三个依赖 `findDeepest` 的用例改成验主路径等价能力，
并新增「没抓到时也不二次遍历」断言。`verify_all` 5 suite 三轮全绿。

## 3.9.9 · 抓得更深、读得更快（versionCode 39）

> 只走官方无障碍树，OCR / 截图整条排除。本版**一行都没砍覆盖率**，
> 砍的是热路径上的重复跨进程调用与反射查找。

### 为什么慢（上一轮定位）
- `nodeText()` 对每个没有文字的容器节点跑 `Class.getMethod` ×4，
  一屏上千节点就是几千次方法查找 + 异常捕获，全在点字热路径上
- 遍历阶段对 48dp 容差内**每一段**都 `refreshWithExtraData()`，
  要对方 App 现场算出整段每个字符的 RectF 再跨进程回传；
  但 `join()` 最终只用命中段或最近段的**一个**起点，其余全是浪费

### 改了什么
- **反射 Method 进程内缓存一次**：`EXTRA_TEXT_GETTERS` 静态解析，
  找不到的方法置 null 直接跳过。行为与旧版完全一致（旧版也是每次 catch 掉继续）
- **逐字位置只给会成为 `pick` / `nearest` 的段请求**：后序遍历下子节点先于父节点，
  嵌套父节点面积更大自动跳过；`nearest` 只在被刷新时才重算
- **每窗口硬上限 3 次**：超过改用 `fallbackStart()` 纯计算按行估算，
  **绝不退回段首**，点中间段仍从中间句读
- **可观测**：新增一行「抓字 Nms / M 字 / 逐字请求 K 次」日志，
  只记耗时与次数，不写任何读到的文字
- 自检镜像同步，新增「密集页面请求次数有硬上界」「超上限后起点仍不退化」两例

### 没动（这是「深」的部分）
整树遍历不早停、`MAX_WALK=10000` / `MAX_SEG=2000` / `MAX_DEPTH=500` 预算不砍、
多窗口全部扫完再全局比面积、可见性误报用快照重算、hint / tooltip / state / paneTitle
照读、按 y 落行的断句、「读多少」三档、长列表后半段命中、放大 / 移动 / 状态机 /
TTS / UI / 主题 / 3.6 蓝球 Logo 全部原样。

只改 `TextGrabber.java` 与 `verify_grabber.py`。`verify_all` 5 suite 三轮全绿。

## 3.9.8 · 彻底拔掉密码保护整套（versionCode 38）

- 删除 `Prefs.K_PWD_GUARD` / `passwordGuard()` / `setPasswordGuard()`
- 删除 `TextGrabber.skipPassword` 字段、`grabFrom()` 里每次点字的开关重读、
  `walk()` 与 `findDeepest()` 里的 `isPassword()` 判断，以及 `isPassword()` 方法本身
- 删除「更多 → 隐私」页的「密码框不朗读」开关
- 自检镜像 `verify_grabber.py` 同步删除两个密码用例与镜像判断
- 理由：不联网、数据不出本地、日志不记录读到的内容；密码特判既没有隐私收益，
  又会误伤验证码 / 金额 / 普通输入框，开启时还给每个节点多一次跨进程 `isPassword()` 调用
- 抓字链路其余部分一行未动：遍历、逐字位置、断句、读多少、放大、移动、TTS 全部原样

## 3.9.7 · 抓字链路按 Android 官方无障碍树契约重做（versionCode 37）

> 只走 `AccessibilityNodeInfo` 树。OCR / 截图 / MediaProjection / 像素识别整条排除。
> 依据：官方 API 参考 + 亲自取回的 AOSP 源码原文（见
> 《看得清_抓字链路_官方契约适配设计.md》《看得清_官方原文核验补录.md》）。

### 改了什么

- **放大态断言**：`grabFrom()` 用 `MagnificationController.getScale()` 显式拒绝放大态抓字。
  官方源码写明 `getBoundsInScreen` 与逐字位置 `RectF` 都会被放大倍率缩放、按视口
  偏移调整；不受影响的 IN_WINDOW key 是 API 36，本工程 `compileSdk 30` 够不着。
- **预算只截收录、不截遍历**：`MAX_SEG` 400 → 2000，且不再是 `walk()` 入口的访问闸。
  旧版一到 400 就整棵子树不再访问，500 段长列表点第 450 段必然抓不到。AOSP 源码里
  预取上限只约束一次请求附带的批次，不是应用层的树遍历预算。
- **文本按官方语义分角色**：`getText()` / `getContentDescription()` 才进连续正文串；
  `getHintText` / `getTooltipText` / `getStateDescription` / `getPaneTitle` 命中时照读，
  但不再拼进正文（不会把「请输入手机号」念成文章）。
- **逐字位置按契约取**：先查 `getAvailableExtraData()`，只对命中段请求一次，长度夹在
  20000；`refreshWithExtraData` 返回 false（节点 obsolete）或 `RectF` 全 null 一律降级
  按行估算，**任何失败路径都不返回 0**（0 = 从篇头读）。删掉没有官方依据的
  2000 / 500 三级退让。
- **可见性重算不重扫树**：`isVisibleToUser()` 在 API 16–29 放大时可能误报 false
  （官方源码原文）；被软过滤的段收进纯数据快照，关过滤时合并重算，不再对同一根
  二次 `walk()` —— 重复 `getChild()` + 多一轮 IPC 正是点字延迟的来源之一。
- **兜底跨窗口全局比较**：`grabAt` 删掉「第一个命中窗口就 break」。
- **句读回扫设上限**：160 字内找不到标点就从命中字附近读，不再退到段首。
- 逐字位置在遍历阶段一次算好存进段数据，后续全是纯计算，快照之后不再碰节点对象。

### 范围

只改 `TextGrabber.java` / `TextLayout.java` 两个 Java 文件，外加两个自检镜像脚本。
`BallController`（移动）、`ComboService`（状态机）、`TtsManager`、`ZoomController`、
`Prefs`、UI、主题、3.6 蓝球 Logo **一行没动**；没加类、没加线程。

### 验证

`verify_all.py` 5 个 suite 跑三轮全绿，新增 3.9.7 验收用例 11 项（长列表后半段命中、
提示文字不进正文、逐字位置三条失败路径、可见性重算 `getChild` 次数恒定、兜底跨窗口、
放大态拒绝、长文中段不从篇头读等）。真编译与真机手感需装机确认 —— 本地沙盒无
JDK / Android SDK，构建与发版由 CI 完成。

## 3.9.6 · 一 / 二级目录层级重做，选中标记换成蓝色竖条（versionCode 36）

> 用户实机截图：「1级目录和2级目录，不明显」；通过后补一句
> 「勾这换别的元素或者更好看的」。
> 3.9.5 的抓字逻辑一行没动，这版只碰界面层。

### 诊断：不是配色丑，是三层同权重

| 层 | 3.9.5 现状 | 问题 |
|---|---|---|
| L1 组名「声音 / 调节」 | 12sp 灰小字，无结构标记 | 看不出是章节 |
| L2 设置行 | 14sp 黑标签 + **蓝色**当前值 | 蓝色被用掉了 |
| L3 展开选项 | 还是 14sp，选中项**蓝色加粗 + 整块淡蓝底 + 几何勾** | 跟 L2 同色同字号，抢色 |

更直接的一击：截图里「音色」和「读多少」**两个菜单同时展开**。
`Ui.SelectRow.toggle()` 各管各的，没有互斥，两块淡蓝底叠在一起，
根本分不清哪组选项属于哪一行。另外 `microsoft_zh-CN-XiaoxiaoNeural`、
`NOT_SET`、`跟随系统默认（Mul...` 这些包名被直接甩在界面上。

### 改法：三层用同一套「蓝竖条」语言，蓝色不再乱给

- **L1**：`Ui.group()` 组名左侧加 3dp 蓝竖条，文字 12sp 灰 → 13sp 加粗主色。
  全局所有分组统一生效，不只是朗读页。
- **L2**：`SelectRow` 展开时整行淡底（`InsetDrawable` 左右内缩 4dp，
  方角不会顶到卡片圆角）+ 左侧 3dp/32dp 蓝竖条 + 箭头朝上。
  竖条默认 `INVISIBLE` 但**一直占位**（padding 5 + 宽 3 + margin 4 = 12dp），
  标签仍与滑块行、分割线严格对齐，展开不会左右跳。
- **L3**：菜单整体缩进、装进更淡的圆角表面；每个选项格内一根贯通的
  2dp 细线，逐格拼成竖引导线；文字 13sp 次级色。
  **选中项改成引导线上一小段 3dp×18dp 蓝色圆角竖条** ——
  取代原来的整块淡蓝底、实心圆点和几何勾。L1 / L2 / L3 三根蓝条
  同语言、不同长短，层级靠结构而不是靠颜色深浅去猜。
- **手风琴**：静态 `WeakReference<SelectRow> sOpen`，全局同时只展开一个，
  点开新的自动收起旧的；弱引用保证 `recreate()` 后不拽住旧界面。
  选中后先收起再 `setSelection`，避免在点击回调里重建菜单。
- **名称说人话**：`TtsManager.friendlyVoice()` 把常见 Neural 音色映射成
  「晓晓 · 女声 / 云希 · 男声 / 云扬 · 男声 / 晓伊 · 女声 /
  云健 · 男声 / 晓双 · 女声 / 云夏 · 童声 / 系统默认」，认不出的
  保留原名 + 语言，不硬猜。引擎默认项只显示「跟随系统默认」。
  **只改 `label` 与显示用 `name` 字面量**，保存 / 比对 / `applyVoice()`
  仍走原始 tag，音色选择零风险。

### 严格范围

本轮只改 3 个 UI 层文件：`Ui.java`、`TtsManager.java`（仅 label）、
`MainActivity.java`（仅默认引擎名）。
`TextGrabber`、`TextLayout`、`BallController`、`ZoomController`、
`ComboService`、`Prefs`、`Theme`、3.6 蓝色玻璃球 Logo 一行没动。
3.9.5 刚修好的触点定位、3.9.4 的「读多少」、3.9.3 的断句全部保留。

### 自检

- `verify_all.py` 基线 5 个 suite 三轮全绿；17 个 Java 文件语法全过；
  XML / workflow YAML 全过。
- 本轮 `git diff --name-only HEAD` 核对：核心 6 个文件均不在改动列表。
- 结果预览：`看得清_层级重设计_对比.png`（现状 vs 新方案，只聚焦「声音」组）、
  `_浅色.png`（读多少展开）、`_深色.png`（全部收紧）。
- 真编译与真机观感以 CI / 装机为准。

### 版本与交付

- `versionCode 36` / `versionName "3.9.6"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9.6` / `apk/看得清-3.9.6.apk`。

## 3.9.5 · 按触点坐标定位，修多层分级页面「点这里读那里」「抓不到字」（versionCode 35）

> 用户原话：「从哪里读应该要定位触点坐标啊，点这里读那里，尤其是多层分级的页面」、
> 「经常抓不到字，尤其是页面分层多的那种」。
> 这两句其实是**同一个根因**：触点坐标没有被真正用来选段。

### 先复现，拿到数字（合成节点树镜像，不靠猜）

| 场景 | 3.9.4 实际输出 |
|---|---|
| 上层标题栏 + 下层四行正文，点在第 3/4 行**空隙** | `None` → 要靠 `grabAt` 兜底，也抓不到 |
| 上层「整张卡片」大节点覆盖触点，下层有更精确的正文行 | `订单卡片（整张卡片文本）` ← 读的不是点的那行 |
| 深树父节点有完整文本、子节点只有零散 label | 只读到最靠下的 `合计 128 元` |
| 下层正文被 ROM 误报 `invisible`，上层有可见节点 | 主路径空手，靠兜底才读一块 |
| 自定义控件只有 `hint` 文字 | `None`（判定「这里没读到文字」） |

### 六条根因

1. **第一个命中的窗口直接赢**：`grabFromWindows` 里 `if (w.pick != null) return`，
   上层窗口哪怕只是个包裹型大节点（整张卡片 / 标题栏）也直接胜出，
   下层真正的正文根本没机会参与比较 → **点这里读那里**。
2. **命中只认严格包含**：`r.contains(px, py)`。多层分级页面里文字节点之间
   全是行间距 / padding / 卡片留白 / 分隔线，点在空隙里一个都命中不了；
   最后 `fallback` 取的是**最上层那个有内容的窗口**（不是离触点最近的），
   从不相干的地方读起 → **经常抓不到字**。
3. **降级估算把 y 抖动放大成字符偏移**：3.9.3 的 `fallbackStart` 用
   `ry×0.85 + rx×0.15` 当全文比例。多层页面里一个节点常是整张卡片 /
   整块 WebView 文本，同一行里手指偏上偏下几像素，估出来的下标都会差出去。
4. **可见性误判只在「整窗收不到」时才重扫**：窗口里只要还有个标题，
   被 ROM 误报的正文整段就丢了。
5. **`nodeText` 只读 text / contentDescription**：多层自定义控件的
   输入提示、悬浮说明、状态标签、分栏标题都是空的 → 误报没读到字。
6. **`screenRect` 用 `getMetrics()`**（不含虚拟导航栏），而触点是
   `getRawX/Y()` 物理坐标；带导航栏 / 分屏 / 底部弹层时 `Rect.intersects`
   会把底部内容当成「滚出屏幕」丢掉。

### 改法：让触点坐标说了算（全部在 `TextGrabber` 内部）

- **全窗口扫描 + 全局比较**：不再「第一个窗口赢」。所有窗口扫完后，
  - 精确命中 → **跨窗口取面积最小**的那段（离字最近的那一小块）；
  - 无精确命中 → **跨窗口取离触点最近**的一段，距离里 y 权重加倍，
    48dp 容差内即命中；
  - 仍无命中 → 用「最近段所在窗口」从点击高度往下接，而不是最上层窗口。
- **逐字位置只给近邻段算**：`Walk.nearTol` 限制只对容差内的段调
  `charStartIn`，否则一屏 400 段每段都 `refreshWithExtraData`，
  点字延迟会回到 3.8 那个坑。**没有引入预扫、没有拆线程**。
- **`fallbackStart` 改成按行落位**：先用 y 判断第几行，行内按 x 估字；
  单行时 y 完全不参与，同一行上下点不会跳字。
- **触点覆盖绕过可见性误判**：`r.contains(px,py)` 为真就信触点、
  不信 `isVisibleToUser()`；用 `visibleSkipped` 记账，只有确实有节点
  被过滤时才关过滤重扫一遍，并重扫前清空首遍结果避免重复段。
- **`nodeText` 反射补读** `getHintText / getTooltipText /
  getStateDescription / getPaneTitle`，低版本没有的方法自动跳过，
  不引入高 API 编译依赖。
- **`screenRect` 改 `getRealMetrics()`**，与 `getRawX/Y()` 同源。

### 严格的外科手术范围

**只改了 3 个文件**：`TextGrabber.java`、`verify_grabber.py`、
`verify_textlayout.py`。
`BallController`（移动）、`TtsManager`、`ZoomController` 与初始快照
`0c2a751` **逐字节一致**；`ComboService` 状态机、`MainActivity`、`Ui`、
`Prefs`、主题、3.6 蓝色玻璃球 Logo 一行没动。
没有 `TextPicker`、没有多窗口合并、没有独立预扫线程 —— 3.8 那套仍是撤销状态。

### 自检

- `verify_grabber.py` 镜像同步：新增 5 个多层场景用例 +
  **旧行为反向验证**（用 3.9.4 的真实流程跑一遍，确认旧输出必须不对），
  两遍全过；既有的 22 个用例仍全绿。
- `verify_textlayout.py`：新增「单行上下点不跳字」用例。
- `verify_all.py` 基线 5 个 suite 三轮全绿；17 个 Java 文件语法全过；
  XML / workflow YAML 全过。真编译以 CI 为准。

### 版本与交付

- `versionCode 35` / `versionName "3.9.5"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9.5` / `apk/看得清-3.9.5.apk`。

### 已知限制（如实说）

- 父节点有完整文本、子节点只有零散 label 时，后序遍历的 `childYielded`
  仍会丢父文本 —— 本版**没动**这条早期验证过的去重逻辑，只读到最贴近
  触点的那个 label。要完整读整张卡片得另改，风险高，先留着。
- Canvas 自绘文字、图片里的字没有文字节点，仍读不到。
- 节点预算（`MAX_WALK=10000` / `MAX_SEG=400`）触顶时可能收不全，
  超长列表若真机复现再单独处理。

## 3.9.4 · 补「读多少」选项（versionCode 34）

> 用户：「读多少选项没了，看一下设计的合不合理，不合理就调整一下」。
> 先查证再判断，结论是**这个能力从来没有过**，而不是被谁删掉的回归。

### 查证结论

- 整仓 15 个提交、全部历史 APK（`球球-2.0` 到 `看得清-3.7`）、所有预览脚本，
  **都没有**「读多少 / 读几句 / 朗读范围」这类设置项。
- 早期版本的设计写在 `README.md` 里：点球 → 点第一句 →
  **「从这句一路念到这一屏结束」**。`TextGrabber.join()` 也是这么实现的：
  命中段从句读处截头，再把阅读顺序里排在它后面的**所有段**接上，没有上界。

### 判定：不合理

| 现象 | 问题 |
|---|---|
| 3.9.3 刚修好「点哪里从哪读」 | 起点可精确控制，**终点却完全不可控**，设计不对称 |
| 一屏上千字 / 长文单节点 | 点一下就被迫听几分钟，想停只能再点球，而这个操作并不显然 |
| 只想确认一个词（药名、金额、验证码） | 也要等整屏读完或手动打断 |
| 没有默认之外的档位 | 长辈用户没有「只读一句」这种轻量选择 |

### 调整：补一行「读多少」

- **位置**：朗读页「声音」组第三行（语音引擎 / 音色 / 读多少），
  复用 3.9.3 通过的 `Ui.SelectRow` 就地展开单选菜单。
  不加组名、不加注释文字、收起态仍一屏；展开是临时状态。
- **三档**：`只读一句` / `读到段末` / `读到屏底`。
  默认 **读到屏底**，与早期版本逐字一致 —— 老用户升级不会突然变短。
  选项下标就是常量值，界面不用做映射。
- **实现**（严格外科手术，不加类、不加线程）：
  - `Prefs`：`K_READ_SCOPE` + `READ_ONE/READ_SEG/READ_SCREEN` + `readScope()`
    getter/setter，默认值只在一处定义。
  - `TextGrabber.grabFrom()` 开头跟 `skipPassword` 一起重读 ——
    界面刚拨完选项，下一次点字就生效，不用重启无障碍服务。
  - `join()`：`READ_ONE` 时连命中段也用 `firstSentence()` 截到第一个句末标点；
    `READ_SEG` / `READ_ONE` 都不接后续段。
  - `joinBelow()`（点在空白处的兜底）同样尊重范围，只取命中高度以下第一段，
    `READ_ONE` 再截一句。
  - `firstSentence()` 找不到标点就整段返回，**绝不切成空串**导致误报「没读到文字」。
- **没动**：`BallController`、`ComboService` 状态机、`TtsManager`、
  `ZoomController`、`TextLayout`、UI 组件本身。`TextPicker` 那套仍是撤销状态。

### 自检

- `verify_grabber.py` 镜像同步：新增 6 个用例（默认升级不变 / 段末 / 一句 /
  三档逐档变短 / **旧行为反向验证** / 未命中时也生效），两遍全过。
  反向验证用真实流程跑 `READ_ONE`，确认结果既不等于旧输出、又等于预期。
- `verify_all.py` 基线 5 个 suite 三轮全绿；17 个 Java 文件语法全过；
  XML / workflow YAML 全过。真编译以 CI 为准。

### 版本与交付

- `versionCode 34` / `versionName "3.9.4"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9.4` / `apk/看得清-3.9.4.apk`。
- Logo 仍是 3.6 蓝色玻璃球；点字等待转圈（3.9.2）、点哪从哪读（3.9.3）保留。

## 3.9.3 · 下拉块重设计 + 点哪里就从哪里开始读（versionCode 33）

> 依据确认过的预览稿落地。核心代码保持 3.9.2 还原后的早期版本，
> 本版只在两处做外科手术式改动，不加类、不加线程、不碰移动逻辑。

### ① 语音引擎 / 音色那「两片」重做

丑的根因：旧版 `Ui.selectRow` 是「标签 + 原生 Spinner」。`darkAdapter.getView()`
给每个 Spinner 套一块 8dp 圆角深灰底、灰字右对齐，旁边再挂一个字体 ▾ ——
一行里三块拼贴，跟分组卡片和细分割线完全不搭，展开后是一堆独立小方块。

- 换成 `Ui.SelectRow`（放在 `Ui.java` 里的静态内部类，**不新增顶层文件**）：
  就是分组卡片里的一行普通列表项，左标签 14sp、右当前值 14sp 强调蓝、最右
  **几何 chevron**（`GlyphView.CHEVRON`，不再用字体 ▾）。
- 点开**就地展开**单选菜单：不是悬浮弹层、不是二级页面、没有 ›。
  选中项淡强调底（`ACCENT_SOFT`）+ 一个几何勾（`GlyphView.CHECK`），
  选中后自动收起。整行 48dp、菜单行 44dp，行高与现有设置页一致。
- 删掉 `Spinner` / `ArrayAdapter` / `styleDropdown` / `darkAdapter` 及其 import；
  `MainActivity` 六处调用改成 `setItems` / `setSelection` / `setOnSelected`。
  `setSelection` 初始化时**不触发回调**，保持原 Spinner 语义。
- 深色仍是中性灰黑，浅色用 `ACCENT_SOFT` 淡蓝，跟随系统主题一起换。

### ② 点哪里就从哪里开始读

早期版本**本来就有**逐字位置（`refreshWithExtraData` → `RectF[]` → 二维
`nearestChar`），唯一毛病在 `TextGrabber.charStartIn`：三档请求都拿不到逐字
位置时直接 `return 0`，`join()` 里 `if (charStart > 0)` 就不截 head。
长文只有一个文字节点时，head 是整篇文章 —— 这就是「点中间一段却从篇头读」。

- `charStartIn`：拿不到逐字位置时改走 `fallbackStart()`，按 **y 估行号**
  （`ry×0.85 + rx×0.15`，x 只做行内微调），再 `sentenceStart` 收敛到句读，
  **绝不返回 0 表示篇头**；短段（<40 字）仍从段首读，别切掉第一个字。
  顺带让 API<26 的老系统也走这条降级，不再一律退 0。
- `TextLayout.scanBack`：标点后面没字（点在最后一句）时旧代码 `return 0`
  且注释写着「从头读」，改成返回命中字附近 —— 从这句读起。
- **没动**：`walk()` 的命中规则、`joinBelow`、`grabFrom` 的线程模型、
  `ComboService` 状态机、`BallController`。没有 `TextPicker`、没有预扫、
  没有拆线程、没有多窗口合并 —— 那些 3.8/3.9 的东西仍是撤销状态。

### 自检

- `verify_textlayout.py` 镜像同步：新增「降级按 y 估行不从篇头读」「短段仍从段首」
  「点在最后一句不退 0」「旧逻辑反向验证」4 个用例（共 16 个，两遍全过）。
- `verify_grabber.py` 的 `char_start_in` 镜像同步（调用同一个 `fallback_start`），
  避免 Java 改了镜像还停在旧值。
- `verify_all.py` 基线 5 个 suite 三轮全绿；17 个 Java 文件语法全过；XML / YAML 全过。

### 版本与交付

- `versionCode 33` / `versionName "3.9.3"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9.3` / `apk/看得清-3.9.3.apk`。
- Logo 仍是 3.6 蓝色玻璃球；点字等待时的转圈加载态（3.9.2）保留。

## 3.9.2 · 核心代码还原到早期版本 + 等待时球转圈（versionCode 32）

> 用户明确要求：「这些核心代码能够还原到早期版本」「什么抓字移动，这些都是我的核心代码」。
> 本版**撤销 3.8 / 3.9 / 3.9.1 对核心代码的全部改动**，回到整仓刚拉下来时的
> 初始快照 `0c2a751`。UI 不动，只加一处用户点名要的加载反馈。

### 还原了什么

| 文件 | 处理 |
|---|---|
| `BallController.java` | **完全还原** `0c2a751`，与基线逐字节一致 |
| `TextGrabber.java` | **完全还原**，与基线逐字节一致 |
| `TtsManager.java` | **完全还原**，与基线逐字节一致 |
| `ZoomController.java` | **完全还原**，与基线逐字节一致 |
| `ComboService.java` | 还原到基线，仅多 15 行加载态（见下） |
| `TextPicker.java` | **删除**（3.8 我新造的类，不属于原有核心代码） |
| `verify_picker.py` / `verify_ball_drag.py` | **删除**（镜像的是被撤销的逻辑） |
| `verify_all.py` | 还原到基线的 5 个 suite |

被一并撤销的「我加的东西」：逐字位置预取、`prepareQuick` 浅扫、独立 `prepH`、
`getRealMetrics` 口径修正、`contentX/contentY` 换算铺满所有路径、半宽偏移修正、
多窗口合并、滚屏重扫、结构诊断日志、抬手轻震、抓不到字的新文案、断句 `sentenceNear`。
**闲置拖球回到最朴素的屏幕坐标直写**：手指挪 Δ、球挪 Δ，零换算。

### 保留了什么

用户认可过的 UI 层一行没碰：柔边环三态球（`BallArt` / `BallView` / `BallPreview`）、
`Ui` / `MainActivity` / `Theme`、深浅主题与「跟随系统」、3.6 蓝色玻璃球 Logo、
`Prefs`（UI 依赖其新增偏好项）。

### 只加了一处：点字后到出声前，球转圈

用户原话：「点了以后它没有马上朗读出来的这个时间，希望悬浮球有一排小球在转圈，
像加载 / 思考那种，起码给个提示，不然不要呆在那里。」

- `BallArt.ST_LOADING`：仍是同一个柔边环，**环内 8 个小点绕圈转**，亮度按相位
  拖尾递减，约 1.1 秒一圈；`SystemClock.uptimeMillis()` 算相位，纯色画，不换素材。
- `BallView`：进入加载态后 `postInvalidateDelayed(48)` 持续重绘，离开该状态
  `onDraw` 不再排队，动画自然停 —— 不引入 Animator、不记额外对象。
  `effAlpha` 把加载态和选取 / 朗读一起算「正在干活」，不被闲置淡出盖掉。
- `ComboService` 相对基线只多 15 行：`waitingSpeak` 标记、`readAt` 里切加载态、
  `startSpeak` / `toIdle` 清标记、`ballStateForCurrent` 认识加载态。
  出声成功 → 框 + 两竖线；抓不到 / 引擎没好 → `toIdle()` 走 `resetLook()` 回空心环。
- **不碰抓字逻辑、不碰移动逻辑、不碰线程模型**。

### 验证

- `git diff 0c2a751`：BallController / TextGrabber / TtsManager / ZoomController
  **零差异**；ComboService 仅 +15 行。
- `verify_all.py` 基线 5 个 suite 三轮全绿；17 个 Java 文件语法全过；
  XML / workflow YAML 全过。真编译以 CI 为准。

### 版本与交付

- `versionCode 32` / `versionName "3.9.2"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9.2` / `apk/看得清-3.9.2.apk`。

## 3.9.1 · 闲置拖球回归修复（versionCode 31）

> 用户反馈：「原本平时闲置状态移动悬浮球，停了它还卡一下，拖的时候坐标也不准，
> 越改越乱」。查下来是 **3.8 我自己引入的回归**，两个症状同一个根因。
> 本版只动 `BallController.java`，其余功能一行未碰。

### 根因：把「球中心对齐手指」的写法套到了「保持按下偏移」上

3.8 为修放大偏移，把 `contentX/contentY` 换算铺到所有路径时，
顺手把两条落位函数「统一」成了同一个形态。但这两条语义本来就不一样：

| 路径 | 语义 | 该不该减半宽 |
|---|---|---|
| `placeBallAtFinger`（放大中跟手） | 球中心 = 手指 | **该减** `width/2` |
| `placeBallKeepOffset`（闲置拖球） | 保持按下时抓球的相对位置 | **不该减** |

`ACTION_DOWN` 里 `offsetX = fx - lp.x` 已经含了 lp.x 基准，
3.8 却在 `placeBallKeepOffset` 里又写了 `lp.x = fx - offsetX - width/2`：

- **① 拖的时候坐标不准**：球恒定偏左上半个球宽/高（实测 -35 / -36 px），
  手指挪多少球也挪多少，但整体不是抓的那个点 → 体感「不跟手」
- **② 停了还卡一下**：`ACTION_UP` 的落位用的是**不减半宽**的公式，
  松手那一帧球突然从偏移位置跳回正确位置（实测跳 72px）
  →  正是用户说的「停了还卡一下」

数值证据（注入 3.8 缺陷跑镜像）：
`Δ=(1,0) 球实际挪 (-35,-36)`、`MOVE=(574,1114) UP=(610,1150) jump=72`。

### 修法：闲置路径回到最简的屏幕坐标直写

- `ACTION_DOWN`：`offsetX = fx - lp.x`、`offsetY = fy - lp.y`，去掉 `contentX()`
  调用（闲置时它恒等于 fx，纯属多余）
- `placeBallKeepOffset` 非放大分支：`lp.x = fx - offsetX`、`lp.y = fy - offsetY`，
  **不减半宽**；与 `ACTION_UP` 落位公式逐字一致
- `ACTION_UP` 的 `ST_DRAG_BALL`：`fx - offsetX` 直写，贴边动画起点也用同一个值
- `ST_ZOOMING` 松手：`onZoomEnd` 已退出放大，直接 `fx - width/2` 落位，不再换算
- `contentX/contentY` **只留给放大期间**的 `placeBallAtFinger`；注释收窄，
  明确「闲置拖球绝不走这里」
- 删掉非放大时算了却永远用不到的 `dragOffsetCx/Cy` 死分支

**保留不动**：3.8 真正有效的 `getRealMetrics()` 放大口径统一（那是修
「放大时球不在手指下」的，用户本轮没有反馈它坏）、3.9 的断句 / 延迟 /
复杂界面 / 反馈、3.6 蓝色玻璃球 Logo。刻意不扩大改动面。

### 自检

- 新增 `verify_ball_drag.py` 6 用例：手指挪 Δ 球挪 Δ、抓点保持、
  松手不跳、边界不跳、贴边动画起点不跳。
- **反向验证**：注入半宽偏移后 5 个断言全部 FAIL（上面那组数值），
  恢复后 6/6 PASS —— 证明测试真的抓得住这个回归，不是碰巧全绿。
- `verify_all.py` 三轮全绿；Java 语法全过；workflow YAML 校验通过。

### 版本与交付

- `versionCode 31` / `versionName "3.9.1"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9.1` / `apk/看得清-3.9.1.apk`。

## 3.9 · 断句起点、延迟、复杂界面、失败反馈（versionCode 30）

> 依据 `/data/workspace/看得清_断句起点_设计审查.md` 与 3.8 真机反馈落地。
> Logo 保持 3.6 蓝色玻璃球不变；放大与手势逻辑一行未动。

### ① 从点的那一句开始读，不再从篇头读

3.8 的段内起点是 `x / 段宽 × 全文长度`：长文自动换行时 **x 只代表行内第几个字，
y 才是行号**。数值模拟：40 行长文点第 20 行行首，真实下标 603、估算只有 64，
再被 `sentenceStart` 一路往回扫到篇头；`scanBack` 找不到标点还直接返回 0。

- **逐字位置移进预扫**：`prepare()` 在后台线程对长文本节点调
  `refreshWithExtraData(EXTRA_DATA_TEXT_CHARACTER_LOCATION_KEY)`，把 `RectF[]`
  转成纯数据缓存（带 `lead` 校正 trim 偏移）。总量预算 4 个最长段，不拖慢预扫。
  点字时 `pick()` 仍是纯计算，**二维最近字符 `dx²+dy²`，x 和 y 都用上**。
- **句起点只在命中字附近找**：新增 `sentenceNear`，回看窗口 240 字，
  找不到标点就**从命中字读起，绝不退 0**；点在最后一句也从这句读，不退篇头。
- **拿不到逐字位置时按 y 比例估行**（`ry×0.85 + rx×0.15`），比 x 比例准一个数量级；
  镜像里反向验证：关掉 y 后断句用例立刻 FAIL。
- `verify_picker.py` 18 个用例覆盖二维逐字、y 比例、无标点不退 0、短段不切首字。

### ② 延迟真的降下来（3.8 残留）

根因：3.8 把 `prepare()` 和点字兜底 `grabFrom()` **都投到同一个 `grabH`**。
用户点球后马上点字（缓存还没好），兜底任务必须排队等整树预扫跑完，
自己再遍历一遍 —— 延迟翻倍，且这段时间一个反馈都没有。

- 拆出独立 `prepH` 专跑预扫，`grabH` 只跑兜底，互不排队。
- `prepareQuick()`：点球时主线程做一次**极浅扫**（预算 300 节点 / 深度 6），
  缓存立刻可用。用户多快点字都不必等后台，快路径不再 miss。
- 后台 `prepare()` 做完完整多窗口 + 逐字位置后覆盖粗快照；
  `publish()` 用 seq 代际比较，旧任务迟到不会覆盖新选取态缓存。
- 覆盖层 `removeView` 改成异步入队，不再占着抬手到 `readAt` 的主线程路径。
- `PICK_DELAY_MS = 0` 保持。诊断日志只记结构数字（`wins/segs/charNodes/seqOk`），
  不记任何内容，真机一眼看出是「缓存没好」还是「扫到了但没命中」。

### ③ 复杂界面抓得到字

3.8 的 `collect()` 只取**第一个收到文字的窗口就 return**：Dialog / WebView /
分屏 / 多浮层里第一个窗口常常只是工具栏，正文全在后面的窗口，直接读不到。

- `collectFull()` 合并**所有**非装饰窗口，按 layer 分组，各自排阅读顺序，
  窗口之间不混排；命中时上层窗口优先，下层窗口也能兜到。
- 父子树去重改稳健：父文本包含任一直接子文本时丢父、保留更细的分行段，
  避免「整篇 + 分行」重复贴两遍。
- 预算 `MAX_WALK 30000` / `MAX_SEG 1200`；`nodeText()` 剥掉 WebView 常见
  HTML 标签；仍不硬信 `isVisibleToUser()`。
- `onAccessibilityEvent` 增加 `TYPE_WINDOW_CONTENT_CHANGED` /
  `TYPE_VIEW_SCROLLED` / `TYPE_WINDOWS_CHANGED`：滚屏或内容变了，节流 300ms
  后台重扫覆盖缓存（**不清空**，避免点字瞬间退回慢兜底）。

### ④ 抓不到字也有明确反馈

- **抬手立刻 `Haptics.tap()`** ——「这一下收到了」的即时反馈，不依赖抓字成功与否，
  低视力用户不用盯着 Toast 等结果。
- 抓不到字：长震（`Haptics.error()`，不依赖视觉）+「这里没读到文字，再点一次」
  + 球回待命（状态可见）+ 结构诊断日志。
- 原 `notifyGrabAborted` 的「这次没读成，再点一下」保留。

### 版本与交付

- `versionCode 30` / `versionName "3.9"`，包名与固定签名不变，可直接覆盖安装。
- CI 自动发到 `v3.9` / `apk/看得清-3.9.apk`。
- 自检：`verify_all.py` 三轮 + `verify_picker.py` 18 用例（含两组反向验证）+
  Java 语法 + 错包名硬断言 + XML/PNG；真编译以 GitHub Actions 为准。

## 3.8 · 放大跟手、抓字低延迟、抓得更全、Logo 回退（versionCode 29）

> 依据 `/data/workspace/看得清_代码审查_放大偏移与抓字链路.md` 落地。
> 只凭代码仓库 + 审查报告 + 长期记忆 skill，一次做完出包，中途不确认。
> 历史已修过的 250ms 等待、抓字后台线程、密码框误判、旋转重算**都没再动**。

### ① 按住球放大，球老实待在手指下面

根因是坐标系混用：屏幕尺寸取 `getMetrics()`（不含虚拟导航栏），
手指坐标取 `getRawX/Y()`（含），`MagnificationController.setCenter` 收的是
「未缩放屏幕相对坐标」。不动点公式 `K = f − (f − S/2)/s` 被喂了两个口径，
中部恒定偏 72px，靠底部被 `clampCenter()` 放大到 258~568px。

- `BallController.measure()` 改用 `getRealMetrics()`（API 17，minSdk 24 安全）。
  数值模拟：S 换成物理尺寸后，所有位置偏移都是 0.0px，且对任意
  f∈[0,S] 都有 K_raw∈[hw, S−hw]，`clampCenter` 不再触发。
- `BallController` 新增 `contentX()` / `contentY()`：放大期间 `lp` 是内容坐标，
  统一走 `zoom.screenToContentX/Y()`；`placeBallAtFinger`、
  `placeBallKeepOffset`、`ACTION_DOWN` 的 offset、抬手落位、
  `animateToEdge` 全部收敛到这一处，不再两条路径各用一套假设。
  不动点条件成立时换算结果恰好等于 fx，所以「窗口不被放大」的 ROM 上也对。
- `TextGrabber.screenRect()` 同步改物理尺寸，别把导航栏高度范围内的文字
  误判成屏幕外丢掉。
- `ZoomController` 只补了口径注释，公式与 clamp 不动（修口径后已不再触发）。

### ② 抓字延迟很低

- **新增 `TextPicker`**：进选字态（`onTap`）就在 `grabH` 后台线程把整屏
  无障碍树预扫成**纯数据**缓存（文字 + 矩形，不持有任何 NodeInfo）。
  用户「点球 → 找字 → 点下去」那一两秒里活已经干完。
- `readAt()` 加主线程快路径：`picker.pick(x,y,seq)` 只做容差命中 + 拼串，
  纯计算、零 IPC、零线程切换，直接 `startSpeak`。缓存未就绪 / 失效
  （`pickSeq` 变化或 8 秒 TTL）才退回原 `TextGrabber.grabFrom` 后台路径，功能不坏。
- `addOverlay()` 把 `bringToFront()`（removeView + addView 两次跨进程事务）
  从 `onTap()` 同步路径挪到下一轮消息循环：覆盖层先就位，用户立刻能点字；
  球稍后重挂到上层，期间覆盖层全透明、视觉无损。
- `abortPendingGrab()` 顺带 `picker.invalidate()`，状态一变缓存立即作废。
- `PICK_DELAY_MS = 0` 保持；`holdMs` 默认 260ms 不动（那是参数取舍，不是延迟）。

### ③ 尽可能抓到更多的字

`TextPicker` 的收集与命中规则（旧 `TextGrabber` 一行未动，作兜底）：

- **容差命中**：精确 `contains`（取面积最小）失败时，取到 bounds 距离最近的
  一段，半径 96dp。点在行间距、字间空隙、TextView padding 上不再退回
  `joinBelow` 把点击点上方整行跳过 —— 这是「有些字抓不到」的主因。
- **不再硬过滤 `isVisibleToUser()`**：ROM 误报 false 时旧版只在「整屏全空」
  才关过滤重扫，个别段被误判就永久丢失。现在只靠 bounds 与物理屏幕相交过滤。
- **去重只丢完全相同的**：父文本仅在与某个直接子节点文本完全相同时才丢，
  不再因为「任一子节点交出文字」就把父节点整段丢掉。
- **`nodeText()` 补齐**：`getText` → `getContentDescription` →
  `getHintText`(26) → `getTooltipText`(28) → `getStateDescription`(30)，
  空输入框、图标按钮、自定义控件也能收到东西。
- **预算放宽**：`MAX_WALK` 20000（原 10000）、`MAX_SEG` 800（原 400），
  长列表后半不再被截断；`MAX_DEPTH` 500 保留防爆栈。
- `charStart` 改用「点击点在段宽里的比例」估算字符下标再往回找句读，
  纯计算，不发 `refreshWithExtraData` 同步 IPC。
- 只取第一个真正收到文字的窗口（层级最高），不把底层 Activity 与 Dialog 混读。

> **如实说明**：Canvas 自绘文字、Flutter / Compose / 部分 WebView、图片里的字
> 本来就没有无障碍文字节点，这一版也抓不到 —— 这不是命中规则能解决的。

### ④ Logo 回退到 3.6 版本那种

从 git 基线提交 `0c2a751` 恢复整套图标（3.9 之前未改过 Logo，基线即 3.6 那套）：

- adaptive 前景：浅蓝细外圈 + 径向渐变蓝玻璃球（#8AB4F8 → #1565C0）+
  左上高光 + 中心白圆（同心双球）
- adaptive 背景：深灰 `#1E1E1E` + 底部一道极淡蓝渐变
- 低版本简版：`solid #1565C0` + `stroke #8AB4F8` 的蓝球
- 五种密度 PNG 与 `mipmap-anydpi-v26/ic_launcher.xml` 一并恢复
- 3.11~3.13 那套「A 双环 / 纯透明 / 删 adaptive 入口」全部作废

### 版本与交付

- `versionCode 29` / `versionName "3.8"`，包名与固定签名不变，可直接覆盖安装。
- CI 用 `versionName` 拼 Release tag，本版自动发到 `v3.8`。
- 静态自检：`verify_all.py` 三轮 + 新增 `verify_picker.py`（含反向验证）+
  Java 语法 + XML/PNG 完整性；真编译以 GitHub Actions 为准，
  交付前在包内验证新类与新资源确实编进去了。

## 3.7 · Logo 透明底补到位（versionCode 28）

> 上一版虽然把 adaptive 背景层改成全透明，但 `mipmap-anydpi-v26/ic_launcher.xml`
> 还在：安装器 / 启动器仍按 adaptive-icon 解析，透明背景会被垫成一块深色方块，
> 用户看到的还是那个丑黑底。这一版把这个入口删掉。

- **删** `res/mipmap-anydpi-v26/ic_launcher.xml`。`android:icon="@mipmap/ic_launcher"`
  现在直接落到五种密度的 `ic_launcher.png`，全程不经过 background 层。
- 五种密度 PNG 仍是上一版那张「对比图中间列」纯透明 A 双环，四角 alpha=0，未改。
- 图形、功能代码一行未动。仅图标资源装配方式变更。
- 代价：API 26+ 不再是 adaptive icon，图标形状由启动器自行裁切，
  但换来的是透明底在任何安装器里都不会被垫色，符合用户要的「就是透明的」。

## 3.7 · Logo 改成纯透明底（versionCode 27）

> 用户看了「透明底对比图」后选了**中间那列「纯透明」**，并强调
> 「它不要那个底啊，它就是一个透明的透明底」—— 不要淡衬、不要描边、
> 不要方块，四角全透明。上一轮推荐第三列淡衬，用户没要，按用户来。
> **这一轮只改图标资源的「底」，图形与功能代码一行未动。**

黑底的三处来源全部清掉：
- **adaptive icon 背景层** `ic_launcher_background.xml`：
  原来全屏填 `#FF1E1E1E`，现在改成 `fillColor="#00000000"`，
  保留空 vector 只是为满足 adaptive-icon 规范必须有一个 background drawable。
- **五种密度 mipmap PNG**：原来用 `tile('A', ...)` 画了圆角深灰方块底，
  现在直接用对比图中间列同一份 `icon_pure_transparent()` 生成，
  四角 alpha=0，一个像素的底都不画。
- **Android 8 以下简版** `drawable/ic_launcher.xml`：去掉深色椭圆底，
  第一个 item 改成全透明占位，只用来给 layer-list 提供 48dp 固有尺寸。

**图形不变**：仍是 A 双环（外柔边环 + 内细实环 + 极小蓝点），
adaptive 前景 `ic_launcher_foreground.xml` 本轮未改。

**如实说明的后果**：
- 白色柔边环在纯白底 / 安装器白底上会几乎消失，只剩蓝点明显；
  深色壁纸下最清楚。这是「纯透明 + 白图形」的必然结果，用户已知悉并选定。
- adaptive icon 背景透明后，部分启动器会自行套一块系统底色，
  桌面上未必真透；安装器与低版本走 PNG，那两处能做到真透明。

## 3.7 · Logo 换成「A 双环」（versionCode 26）

> 用户反馈上一版 Logo 太丑。根因：柔边环 + 两条白色竖线缩到桌面尺寸
> 像播放器暂停键，半透明环在 48dp 下也发虚。给了四个候选，用户选 **A**。
> **这一轮只改图标资源，功能代码一行未动。**

- **adaptive icon 前景**：外柔边环（径向渐变，峰在 viewport r≈33）+
  内细实环（r=20，1.8 描边）+ 极小蓝色中心点（r=4.7，#4AA8FF）。
  两条白竖线删除。
- **低版本简版** `drawable/ic_launcher.xml`：layer-list 改成同构双环 + 蓝点，
  外环 r≈14.8dp、内环 r≈9.1dp、中心点 r≈2.1dp。
- **五种密度 PNG**：直接用候选预览脚本 `tile('A', ...)` 同一份几何生成，
  保证交付图和真实图标逐像素同源，不再是「图好看、装上不一样」。
- **背景不变**：仍是中性深灰 `#1E1E1E`，桌面图标固定不随 App 深浅主题变。

**未动**：球的三态柔边环、主题跟随系统、中性深色配色、TTS、抓字、放大、
悬浮球手势。用户明确「只改 logo 就行了」。

## 3.7 · 半透明柔边环三态 + 主题跟随系统（versionCode 25）

> 前几轮把球理解成「对齐苹果缩放控制器图标」「找素材」「四箭头十字」，
> 全偏了。用户最终自己定死方案：它应该是**半透明矢量图，一个环，周围渐变模糊**；
> 三态是同一份图形换填法，不是三套图标、不是位图、不是自绘箭头。
> 同时按实测反馈改了主题默认值与深色配色。
> **TTS、抓字、放大、悬浮球手势逻辑一行未动**，改的全是绘制与主题。

- **球重画（`BallArt`）**：径向渐变生成 alpha，边缘渐变淡出形成柔边，
  不是硬描边。三态严格按定义：
  - 闲置 / 默认 → **半透明柔边环，中间一笔不填**，底下内容透得过来，静止
  - 点一下（选字）→ 同一份图形**填实成实心球**
  - 朗读中 → **退回框（还是环，球心仍透明）**，框里出现**两条同色竖线**
  - 按住放大复用「实心」这一态，不额外造第四种形态
- **换色同构**（用户明确「其他颜色也是这个逻辑」）：只改渐变里的颜色值，
  环 / 球 / 框 / 竖线永远是同一个颜色，形态完全不变；默认白色。
  之前那套「按底色亮度自动取深色符号」已删除 —— 竖线必须和框同色。
- **预览与色卡同步**：`BallPreview` 从六态改成三态；
  `Ui.BallChipView` 画柔边环并垫一层中性底，否则白色默认款在浅色界面上看不见。
- **Logo 同构**：adaptive icon 前景改成径向渐变柔边环 + 两条白竖线；
  背景与低版本五种密度 PNG 全部换中性深灰，白环才显出来。
- **默认改成「跟随系统」**：`Theme.MODE_DEFAULT = MODE_SYSTEM`。
  之前写死深色，用户明确说默认不是深色模式。
  `MainActivity.onCreate` 里按当前深浅 `setTheme(...)`，让 Spinner / Switch /
  Toast 这些原生控件也跟着走，不只是自绘控件变色。
- **深色就是深色，不再是深蓝底**：`Theme` 深色分支从
  `#0B0E13 / #151B25 / #1C2330` 那套蓝灰换成中性灰黑
  `#121212 / #1E1E1E / #262626 / #2C2C2C / #333333`，
  `colors.xml` / `styles.xml` 同步拆成浅色、中性深色两套。
- **一屏约束保留**：预览行 96dp、色卡行 64dp，悬浮球页仍不需要上下滑。

**取舍**：球本体是 Canvas 径向渐变（等价于矢量径向渐变），
adaptive icon 是真正的 vector drawable；Android 8 以下不支持 adaptive icon，
那五种密度的 `ic_launcher.png` 保留为位图兼容，视觉上做成同样的柔边效果。
半透明白环叠在纯白内容上会偏淡，绘制时加了一层极淡暗衬（alpha ≈ 20/255），
不改变三态形态。

## 3.7 · 悬浮球对齐 iOS 缩放控制器（versionCode 24）

> 前几轮把「对齐苹果」理解成了半透明 / 贴边 / 闲置淡出，其实指的是**那个图标本身**：
> 一个圆、白细边、正中一个小圆、北南西东四个小三角箭头，像个十字架。
> 这一轮按这个重画，并按「默认就是苹果那种白色」「Logo 也要白色」落地。
> **TTS、抓字、放大、悬浮球手势逻辑一行未动**，改的全是绘制与设置界面。

- **球图标重画**：`BallArt` 统一画法（真球与界面预览共用一份），圆 + 白细边 + 中心小圆 + 四向小三角。不再是眼睛 / 声波 / 放大镜，也不再是高饱和发光球。
- **默认改白色**：`Prefs.COLORS[0]` = 纯白（iOS 缩放控制器的白色款），`DEF_COLOR_INDEX` 仍为 0。其余六色重调为雾蓝 / 松绿 / 蜜金 / 陶红 / 薰紫 / 石板，降饱和、统一明度。
- **符号自动取色**：白球用深灰箭头、深球用白箭头，白色壁纸和深色壁纸下都看得清四个箭头。
- **状态逐态对齐**：常态标准；按住放大 → 箭头外扩 + 外环；点一下选字 → 中心圆填实 + 外环；朗读中 → 中心两竖 + 外环；另在预览里给出「放大后拖移」「闲置淡出」两态。
  - **没有引入** iOS 的「轻点两下」「单点弹菜单」等新手势：那会顶掉现有「点一下读字 / 按住放大」，只借它们的状态视觉，不动分发逻辑。
- **状态不再整体换底色**：旧版选取态变绿、朗读中变橙，会把用户选的颜色盖掉，正是「换色不明显」的根因。现在状态差异靠中心图形与外环，球色始终是用户选的那一个。
- **颜色选择重做**：新增 `BallPreview` 一行摆齐六个状态的球；小圆点换成 38dp 球本体色卡 + 选中外环 + 右下白勾 + 名字高亮。点色卡，六个预览球和真球一起换色。
- **Logo 改白**：adaptive icon 前景 = 白色圆 + 深灰四箭头十字，背景改中性深灰，低版本五种密度的 `ic_launcher.png` 与简版 shape 同步换成白色，去掉全部蓝调。
- **一屏约束保留**：预览行压到 96dp、色卡行 64dp，悬浮球页仍不需要上下滑。

## 3.7 · 按实测反馈重设计（versionCode 23）

> 上一版是「自己造了一套设计语言」，真机用下来不合格。这一版按已确认的预览稿落地，
> 套的是平台原生紧凑设置列表范式，不是现成设计稿的照搬。
> **TTS、抓字、放大、悬浮球手势逻辑一行未动**，改的全是界面层。

- **无大标题**：底部选项卡已标当前页，状态栏下直接是全局主控条，不再重复一遍页名。
- **全局主控条**：正常态只有一行（绿点 + 悬浮球 + Switch）。状态说明与去设置页按钮只在服务异常时出现。
- **紧凑分组列表**：14 / 12 / 11sp 三档字号、48dp 行、4dp 栅格、组间 12dp；无卡片标题、无注释文字、无组间分割线。
- **零折叠、零二级入口**：引擎详情、音色详情、诊断日志、二维码折叠全部删除；全 UI 不再出现 › 箭头，动作一律右侧圆形按钮直接执行。
- **恢复默认重做**：从「› 文字按钮 + 确认弹层」改成「行为」组内一行 + ↺ 圆钮，点一下当场恢复并重建界面，不弹层、不进二级。
- **二维码 + 微信号**直接铺在「更多 → 联系作者」，不折叠；「查看源码」删除。
- **正式主题切换**：「更多 → 外观」三段（跟随系统 / 深色 / 浅色）切换整套 Token，含系统栏图标明暗；默认深色，老用户升级不会突然变白。Theme 改为运行时调色板，界面代码用的时候才读，apply + recreate 整屏生效。
- **球预览整块删除**：3.7 那块「黑底白底切换」的预览及其按钮没有实际意义，这版取消。放大页保留一行 60dp 实时预览。
- **删掉的**：首次 3 步引导、页脚版本号、诊断与日志、震动「试一下」、语速/音调的单项重置按钮、查看源码。
- **保留的**：全部分组仍在一屏内；小屏上 ScrollView 仅作兜底，正常不需要上下滑。

## 3.7 · 现代 UI 重设计（versionCode 22）

> 界面层整体重排。**TTS、抓字、放大、悬浮球手势逻辑一行未动**；
> 改的是「怎么把状态显示出来」。

- **结构**：三个能力页（朗读 / 放大 / 悬浮球）+ 一个收纳页（更多），底部四格导航，图标 + 文字双编码。
- **全局主控条**：常驻每页顶部，悬浮球显隐是全局主控，不随 Tab 消失；状态由 Switch 表达，下方只说服务状态。
- **Design Tokens**：三层表面高程、语义色、sp 字体阶梯、8pt 栅格、20dp 卡片、单屏唯一渐变主操作。
- **组件**：SectionCard / ValueSlider（数值 + 刻度 + 默认值 + 实时预览 + 单项重置）/ TokenChip / PreviewCanvas / 试听台 / Confirm Sheet。
- **实时预览**：放大页示例文字随倍率同步放大；悬浮球页给出大小、颜色、不透明度的浅底 / 深底预览。
- **隐私前置**：「不联网、不上传」从页脚小字变成「更多」首屏信任卡；二维码、诊断日志、引擎包名收进折叠二级入口。
- **文案**：全量换成「说结果、说动作、说状态」；Toast 带状态图标；所有开关改正向陈述。
- **首次使用**：可跳过的 3 步引导；动效遵循系统「减少动画」开关。
- **未做**：浅色主题整套 Token 与切换入口（工程历来只有深色，双份 Token 风险高）；Figma 实体文件不交付，交付的是可运行代码。
- **刻度口径**：方案写 1× / 默认 2×，工程既有倍率范围是 1.5×–5×、默认 2.5×，按工程既有值保留，未改逻辑。

## 3.7（密码保护开关 + 一键推荐）

> 只加两处可见功能、固定签名密钥。**球的手势、悬浮球、放大、状态机、
> 朗读引擎一行未动**；改动集中在设置项、抓字里的三行判断和界面的一张新卡片。

### 密码保护：做成开关，默认关
- 3.6 撤掉了 `isPassword()` 过滤（验证码 / 金额 / 输入框不再被误判），
  但代价是公共场合可能把明文念出来。3.7 把这条行为交给用户：
  - **默认关** = 3.6 行为，点哪读哪，抓字最全；
  - **打开** = 3.5 行为，主路径与兜底路径都跳过密码框。
- 位置：App →「联系」页 →「推荐与隐私」卡片 →「密码保护：关/开」。
- 开关值每次点字时重读，拨完立刻生效，不用重启无障碍服务。
- 实现：`Prefs` 加一个键，`TextGrabber` 在 `grabFrom()` 开头刷新一次，
  `walk()` / `findDeepest()` 各加一个条件判断。

### 一键推荐给朋友
- 「联系」页同一张卡片新增按钮，用系统分享发出纯文字 + 下载链接，
  微信里可直接转发；没有可用分享目标时自动退回到剪贴板。
- 链接只写在 `res/values/strings.xml` 的 `share_download_url` 一处。
  以后换成国内短链（蒲公英等），改这一行 + 重跑 `make_qr.py` 即可，
  不用碰 Java 代码。

### 固定签名密钥（不发版也该做的事）
- 之前每次 Actions 构建都在全新 VM 上临时生成 `debug.keystore`，
  **每个版本签名都不同，用户只能卸载重装**。
- 现在签名密钥加密存进仓库 Actions Secrets，构建时解码使用，
  从 3.7 起所有版本同一把密钥，可以直接覆盖升级。
- 密钥文件本身**不进仓库**，符合刚做完的密钥外显排查结论。
- ⚠️ 3.6 → 3.7 仍需卸载重装：3.6 那把临时密钥随 runner 销毁，找不回来了。
  从 3.7 往后就不用了。

### 不改的部分
`BallController` / `BallView` / `ZoomController` / `ComboService` /
`Haptics` / `TtsManager` / `TextLayout` / `AndroidManifest.xml` 均未改动。

- versionCode 21 / versionName 3.7

## 3.6（体验回退版：抓字更全、点字更快）

> 依据真机诊断日志与维护者决定：把 3.5 里两条影响手感的保护退回去，
> 回到早期版本"点哪读哪、抬手就读"的体验。3.5 的稳定性修复全部保留。

### 抓字
- **不再过滤密码框**。3.5 在主路径 `walk()` 和兜底 `findDeepest()` 都加了
  `isPassword()` 判断；部分 ROM 会把验证码、金额、自定义输入框误报成密码，
  点上去直接"这里没读到文字"。现按维护者要求移除两处判断及相关方法，
  节点照收、照排序、照断句。
  - **代价：点中真正的密码框会原样念出明文**，公共场合请留意；
    日志仍然只记字数、不记内容（3.5 的隐私修复保留）。
- **兜底路径节点预算放宽到 30000**（原与主路径同为 10000）。3.5 为避免
  `StackOverflowError` 给兜底加了深度与节点闸；深度上限 `MAX_DEPTH` 保留，
  预算放宽，避免"主路径被截断后兜底也读不全"。

### 延迟
- **取消抬手后固定 250ms 等待**（`ComboService.PICK_DELAY_MS = 0`）。
  覆盖层是同步撤掉的，不必再等窗口"恢复常态"；回到早期版本的抬手即抓。
  唯一固定延迟从 250ms 降到 0，打断检测、作废提示、抓字后台线程都不变。
  极少数机型若出现抓到浮层，把这个常量调回 60~120 即可。
- 3.5 的"点了没反应"提示、TTS 跨线程 `volatile`、试听修复、密码之外
  的隐私修复一律保留——这一版只退体验，不退稳定性。

### 构建
- `build_apk.sh` 不再写死 Windows 的 `.exe` 与 `C:/Users/...` 路径，
  Windows / Linux / macOS 通用；找不到 `JAVA_HOME` 时会从 `javac` 反推。
- 新增 `.github/workflows/build-apk.yml`：push 到 `main` 自动装
  Android SDK 30 / build-tools 30.0.3 → 出包 → 上传 artifact →
  回传 `apk/` → 发布 Release。安装包今后不用本地编译。

- versionCode 20 / versionName 3.6

## 3.5（安全与"没反应"专项）

> 一次完整的代码审查后修的 8 个问题。重点在**隐私承诺兑现**和**消除"点了没反应"**。
> 没有新增功能，没有改默认交互（点=朗读、按住=放大、拖=挪球），没有新增权限。

### 隐私
- **日志不再记录抓到的文字**。以前会把抓到内容的前 20 个字写进 `qiuqiu.log`，
  而这份日志能导出成 `.md` 存进「下载」、界面上还有「复制日志」——
  验证码、金额、药名、私聊会被永久留在手机里，还能一键复制出去。
  这跟 README 里"不记你读到的任何文字"是直接冲突的。现在只记字数。
- **密码框一个字都不读**。`isPassword()` 过滤，主路径和兜底路径都加上
  （只挡一条等于没挡）。Android 只保证"不把密码放进无障碍事件里广播"，
  并不阻止服务遍历节点取文本，这条判断只能由我们自己来做。

### 消除了三类"点了没反应"
- **选字被打断时不再静默**。抬手后要等 250ms 才抓字，这期间一旦窗口切走
  （弹输入法 / 来通知 / 切 App），原来直接丢掉、不给任何反馈。
  现在会震一下 + 提示"这次没读成，再点一下"。
  用户自己取消（点球、按住放大）的仍然沉默——那些动作本来就有反馈。
- **试听不再被自己掐掉**。「试听一句」以前先发声、后停止，一声都听不见。
- **抓字途中被打断也会提示**（这条窗口更长，其实比上面那条更容易撞到）。

### 稳定性
- **TTS 跨线程状态加 `volatile`**：`serial / ready / failed / cnOk / session / chunkTotal`。
  以前主线程写、引擎回调线程读，可见性没有保证，表现为偶发的
  "读两个字球就跳回待命""球卡在两竖"——真机上几天撞一次、撞到还复现不了。
- **兜底抓字路径加了深度上限和节点预算**。以前只有递归没有闸，病态深树会
  `StackOverflowError`，而异常被一律吞成"这里没读到文字"。

### 其它
- **「球相关恢复默认」恢复的真的是默认值了**。按钮里写的是 3.4 之前的旧数字
  （92% / 闲置 30%），跟界面显示的"现在是 100%"对不上。默认值已抽成共享常量。
- **README 与代码对齐**：语速实际是 0.5~3.0（默认 2.0）；闲置淡出默认已关闭；
  下载文件名不再写已弃用的「明读」。

## 3.4

> 本次为 AIDE（手机端）导出的 3.4 源码同步。版本号 `versionCode 18 / versionName 3.4`。
> 涵盖 3.1–3.4 的累积改动，重点在**触感三档化、语速与不透明度默认值迁移、TTS 引擎枚举修正、无障碍开关与悬浮球重建的体验修复**。

### 触感（震动）三档化（3.2 起）
- **长按放大 = 强震**：80ms + 满振幅（系统通道给不了强度保证，靠回退通道的时长+振幅拉开体感差距）。
- **轻点 = 弱震**：25ms + 弱振幅（110），不再是"只是短一点"。
- **取词全程不震**：进选取态、开始朗读都不再震动，改靠球的颜色提示（选取态绿、朗读中橙）。
  - 代价：低视力用户原来靠震动确认"进入选取态/开始读"，现在只能看颜色；但"读不到字"的长震（error）保留，作为失败报警。

### 语速（3.3）
- 默认值 **1.0 → 2.0**，并对老用户做**一次性迁移**（只迁还停在旧默认值 1.0 的，主动调过的 1.5/0.8 等不动）。
- 滑杆上限 **2.0 → 3.0**（50~300），但明确标注 2.0 以上"引擎不一定买账"，避免用户拉到顶发现没变化以为是 App 坏了。
- `ComboService` 计算超时用的 rate **夹到 2.0 以内**：framework 不对 `setSpeechRate` 做上限 clamp，按 3.0 算超时会导致长文念到一半被切断，宁可宽松不可误杀。

### TTS 引擎枚举修正（3.3）
- 枚举顺序改为 **`getEngines()` 为主来源、包查询补齐**，修复原来"列表第一项不可预测"导致界面显示与实际用的引擎对不上的问题。
- 修复 `TextToSpeech` 构造时 **listener 传 null 引发的 NPE**（被外层 catch 吞掉，表现为列表永远不全）。
- 缓存**系统默认引擎包名**，供界面"跟随系统默认"正确显示跟的是谁。

### 不透明度默认值迁移（3.4）
- 默认值 **92% / 闲置 30% → 都是 100%**（即"闲置不变淡"），老用户一次性迁移。
- 界面新增"闲置不透明度"说明行，仅在 100%（=不变淡）时出现提示。

### 无障碍开关 & 悬浮球体验修复
- **开关永远可点**，不再 `setEnabled(false)`：之前禁用导致"点了去设置页"的引导永远触发不到，表现为"怎么点都没反应"。
- 状态区分三态：**没授权 / 已授权但服务没连上 / 都好**；把"设置里开着但服务进程没了"单独说清楚（两者不是一回事）。
- **延后按事实再刷一次状态**：挂窗口、重绑服务都是异步的，立刻查会误报"未运行"。
- **悬浮球重建（BallController）**：view 已脱离窗口时丢弃并重建，修复"开关关了再开怎么点都没反应"。

- versionCode 18 / versionName 3.4

## 3.0

### 震动：这次不是猜的，是看了你贴的日志

日志（小米 24117RK2CC / Android 16，SDK=36）给出三条硬证据：
- `I/haptic: 初始化 ok 有马达=true 可控振幅=true` → **马达在，而且支持振幅**
- `I/haptic: ready 40ms / speak 70ms / tap 30ms` → **每一次调用都成功发出**
- **全篇没有一条"失败"或"跳过"**

也就是说代码这一侧没问题，是**系统把这一下吞了**。

**根因判断**：之前只走原始 `Vibrator.vibrate()`。在小米 + Android 16 上，
这条路的调用会返回成功、日志也打印，但系统不一定真的震 ——
它受「触感反馈」强度、省电模式、应用自身的振动开关共同影响。

**改法**：加上**系统自己的 UI 触感通道**，这也是所有正常 App 做按键反馈的方式：

```java
view.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS);
```

- 优先走系统通道（由系统"触感反馈"开关统一管，默认开）；返回 false 才退回原始 Vibrator
- 悬浮球正好是一个真实挂载的 View，天生适合走这条路
- 错误提示那记长震（200ms）仍走原始接口，系统通道给不了这个长度
- 日志里会写清楚走的是哪条路，下次一眼能看出来

「试一下」的提示也改成了小米的具体路径：
1. 设置 → 声音与触感 → 触感反馈（强度别拉到 0）
2. 设置 → 应用设置 → 应用管理 → 看得清 → 通知管理 → 振动
3. 关掉省电模式

### 日志
- 开头那行现在带 **App 版本**：`看得清=3.0 SDK=36 设备=Xiaomi ... 系统=16`。
  以前只有"版本=16"，分不清是 App 版本还是安卓版本。

- versionCode 14 / versionName 3.0

## 2.9

### 震动：按查到的资料改了实现方式
联网查了别家的做法和常见坑，两条关键结论：
- **单次震动要用 `createOneShot`**，不能一律用 `createWaveform({0, n}, {0, amp})`
  —— 首段 0 时长在部分 ROM 上会整个不生效
- **Android 8+ 要带 `AudioAttributes`**，用途标成
  `USAGE_ASSISTANCE_ACCESSIBILITY`（无障碍反馈），静音/勿扰模式不该拦它

另外查到国产 ROM（MIUI / EMUI / ColorOS）会在
「设置 → 应用管理 → 看得清 → 通知管理 → 振动」里**默认关掉应用的振动权限**，
这很可能就是真机上没反应的原因。

### 震动自查：结果不再一闪而过
之前只弹 Toast，你根本记不住写了什么（这次就是），这是我的错。现在：
- 点「试一下」，**结果常驻在按钮下面那行文字里**，什么时候看都行
- 指令发出去但没感觉时，直接列出该查的两处（静音模式 / 应用的振动开关）
- 失败时把异常原文显示出来，可以截图发我

### 日志功能（按你说的三件事改了）
1. **一键复制**：日志区新增「复制日志」按钮，整份日志进剪贴板，直接粘给我就行
2. **路径可自选**：「导出日志」改成弹系统文件选择器，存哪由你定。
   走 SAF，**任何安卓版本都不再需要存储权限**
3. **默认导出 md**：文件名改成「看得清日志_日期.md」，内容带标题、
   导出时间、设备信息，日志正文放在代码块里 —— 发给开发能直接渲染

顺带：因为改用 SAF，仓库里的 `WRITE_EXTERNAL_STORAGE` 权限已经删掉了
（兜底路径改写到应用私有目录，也不需要权限）。

### 日志功能完整性核对
`Log` 类本身是完整的：初始化、按级别写、裁剪（3000 行 / 150KB）、
最近 60 条供界面显示、清空、导出、路径查询都在，用的是独立后台线程，
不阻塞主线程。之前只是**导出方式**和**取用方式**不顺手。

- versionCode 13 / versionName 2.9

## 2.8

### 真机测了还是不震 —— 查出三处会静默失败的地方

排查结果：权限在、默认值是开、`onZoomStart` 里也确实调用了。
问题全在 `Haptics.buzz()` 内部，三处任意一处都足以让震动整个失效：

1. **用 `hasVibrator()` 当门槛**：部分机型谎报"没有马达"，
   这一句就把整个功能关掉了，日志还只写一句"设备没有马达"。
   → 不再拿它当门槛，直接震，震不动再记日志。
2. **振幅混着传**：设备不支持振幅控制时混传 255 和 `DEFAULT_AMPLITUDE(-1)`，
   部分 ROM 的 `createWaveform` 直接抛异常，被 catch 吃掉。
   → 只有系统明确说"支持振幅控制"才带振幅，否则走最兼容的老 API。
3. **震动调用排在 `onZoomStart` 末尾**：前面任何一步出问题就轮不到它。
   → 提到方法第一行，先震再做别的。

顺带：缩放那一下从 45ms 加到 60ms。

### 加了自查手段（这是这版的重点）
- 「球」页震动那一行现在是 **「震动反馈：开」+「试一下」** 两个按钮。
  **不管开关是开是关，点「试一下」都会震一次** ——
  原来只能在"把开关打开"的那一刻试，开关本来就是开的话反而没法验证。
- 下面多一行诊断：`系统说有马达 · 振幅可控：是/否`，
  失败时 toast 直接把异常文字吐出来，可以照抄给我。
- 所有震动（成功/失败/原因）都写日志，搜 `haptic`。

- versionCode 12 / versionName 2.8

## 2.7

### 补上"按住放大"的触感 —— 这才是震动的主角

之前四五个地方都震（进选字、开始读、读不到、取消），
唯独**按住球、画面放大的那一刻一次都没震**，等于最该震的那下没接上。

对齐 iOS 的缩放控制器：按住控制器，**缩放生效的那一瞬间震一下**，
用户"感觉到震动"就知道画面已经放大了，接下来拖手指就行；
松手缩放结束，不再震（Apple 支持文档原话：按壓螢幕並於感覺到震動時放開）。

- `Haptics.zoom()`：单发、干脆的一下（45ms，最大振幅），
  不用连续震动 —— 按住期间一直震既耗电，又让人分不清是手指在动还是它在震
- 开关打开时先震这一下，让人当场确认"接上了"
- 开关文案改成「震动反馈」，不再只写"点按时"
- versionCode 11 / versionName 2.7

## 2.6（收尾版：全量代码审查后修的一批真 bug）

### 会让整机"点不动"的
- **选字态覆盖层只认 ACTION_UP**：滑动返回、锁屏、来电、分屏都只发 `ACTION_CANCEL`，
  收不到 UP 就永远不会撤掉那层全屏透明窗口 → **整块屏幕所有点击被吃掉**。
  现在处理 CANCEL，并加了 8 秒超时兜底、切 App 兜底、滑动超过阈值直接取消。

### 会造成卡死/断流的
- **抓字在主线程**：一屏几千个节点、每节点数次跨进程调用，长列表上一点就 ANR。
  现在抓字走独立 HandlerThread，抓完回主线程复核状态再朗读。
- **朗读 10 分钟硬顶**：长文念到第 10 分钟被看门狗强行掐断。
  改成每读完一段续命 120 秒，上限 30 分钟只防"引擎彻底不回调"。
- **引擎中途拒收没 stop**：前面几段已经在响，界面却回待命，再点一次就叠音。

### 旋转/分屏
- 屏幕尺寸只在建球时取过一次：转横屏后球按竖屏高度 clamp，**球跑到屏幕外再也点不到**；
  放大中心坐标也全是旧值。现在 `onConfigurationChanged` 里重算并收拢。

### 状态机
- 选字态下停止朗读排的"1.5 秒兜底重建"，会在用户正在挑字时把引擎 release 掉，
  点字只得到"引擎还没准备好"。现在选字期间顺延。
- 朗读中按住球放大：只改了状态没确保闭嘴，松手后点球进的是选字态而不是"停止"。

### 界面
- 「闲置时」滑杆改了不生效（漏了 refresh）
- 试听会劫持球的朗读状态、两段声音叠在一起
- 每次回到前台都重建 TTS 探针（主线程同步 IPC，卡一下）
- 导出日志在 Android 7~9 上缺运行时权限，必定写失败

### 细节
- `joinBelow` 用 `top` 判会漏掉"点击点落在这段中间"的整段
- 倍率存过 1.0 时按住有外环却不放大（Prefs 里夹到 1.5~5.0）
- 每帧重复 setScale，部分 ROM 放大动画被打断、拖动掉帧
- 数组越界式：倍率显示成 25%（上版遗留）
- 静态监听器攥着 Service 不放，关服务后整份泄漏
- 探测用的 TTS 实例异常路径不 shutdown
- 语言不支持时假装设置成功

### 一并说明
- 这轮是用独立审查 + 人工复核交叉比对出来的，共 6 个 P0 / 12 个 P1 / 9 个 P2
- versionCode 10 / versionName 2.6

## 2.5

### 系统栏不再是一条黑带
- 状态栏用背景色 `#0D1117`，导航栏用底栏色 `#161B22`，加上 28+ 的分隔线统一
- 原来走主题默认：经典三键导航时底部是一条纯黑，顶部也跟内容割开，
  整个 App 像被框在黑盒子里

### 新增第四个页签「联系」
- 作者微信二维码（裁掉了原图那句说明，留了扫码白边）
- 微信号 `Vssfsg` 大字显示 + 一键复制按钮（复制后震动一下并提示）
- 「关于」里带版本号、隐私承诺、开源地址

### 下载入口修正
- 原来 README 里写 `releases/xxx.apk`，而 `releases` 是 GitHub 的保留路径，
  仓库右侧的 Releases 页也是空的（从没建过 Release），点进去像"假链接"
- 安装包目录改名 `apk/`；最新版走 GitHub Release 的固定地址
  `releases/latest/download/kanqing.apk`，以后发版不用再改 README
- versionCode 9 / versionName 2.5

## 2.4

### 修掉一个"打开就是废的"bug
`tabIndicator` 用了 `MATCH_PARENT` 高度，而 `tabHost` 是 `WRAP_CONTENT`。
FrameLayout 于是把高亮条量成"可用高度 = 整屏"，底栏被撑满全屏、正文被挤成 0 高。
2.3.1 里就是这个结构 —— 打开 App 只看到一条铺满屏幕的渐变条，正文全没了。
现在给底栏一个确定高度（52dp），高亮条在里面按 44dp 算。

### 页面结构：从"一页一巨卡"改成"一页几张小卡"
- 朗读页：9 个控件原来糊在一张卡里 → 拆成「声音」「语速与音调」「试听」三张
- 放大页：拆成「放大倍率」「手感」两张
- 球页：拆成「外观」「颜色」「行为」「其他」四张
- 每张卡加一行小标题，让分组看得出来

### 顺带修的
- **倍率显示成 "25%"**：滑杆名从「放大倍率」缩成「倍率」后，格式化函数没跟着改
- **球相关恢复默认后球不刷新**：少了 `ComboService.refresh()`
- **行内"重置"点不中**：点击区只有 22dp，抬到 40dp
- **页签按下没反馈**：背景被清空后连按压态也没了，补一层 StateListDrawable
- **下拉框看不出能点**：换背景后原生箭头没了，套一层带 ▾ 的盒子
- `rebuild()` 从 `finish()+startActivity()` 改为 `recreate()`
- versionCode 8 / versionName 2.4

## 2.3.1

只做优化，没动交互。

- **颜色块不再被裁**：7 个 34dp 色块 + 间距 = 298dp，360dp 窄屏只剩 2dp 余量，
  320dp 直接切掉最后一个。套一层横向滚动，任何屏宽都完整
- **页脚对比度**：12sp 小字原来用 TEXT_3（4.1:1），达不到 AA；换 TEXT_2（6.1:1）
- **状态卡瘦身**：去掉和开关卡重复的"点球朗读/按住球放大"，从三行压到一到两行，
  首屏少占一块高度
- **开关染色**：系统 Switch 默认是主题的青绿，跟品牌蓝不搭，拇指/轨道改成 ACCENT
- **日志区去掉卡片套卡片**：球页本身就是一张卡，里面再套一张会双倍内边距 + 两条描边
- 手机不支持震动时，按钮置灰（原来只是 disabled，看着还是能点）
- versionCode 7 / versionName 2.3.1

## 2.3

### 界面
- **底部导航独立成模块**：底色比内容区亮一档，顶上一条细线切开；高亮条改成一条渐变条，
  切页时 180ms 横向滑过去，内容同时淡入
- **顶部开关重做并拆卡**：原来"一个按钮 + 三行状态文字"挤在一张卡里。
  现在上面一张卡只有标题「悬浮球」和一个系统 Switch，状态另起一张卡
- 开关显示"想不想开"，实际有没有挂上由状态卡说（否则球挂不上时开关会永远点不动）

### 手势
- **放大松手后，球留在手指最后的位置**，不再飞回原处。
  球本来就是被手指拖过来的，留在手底下才符合直觉
- **自动贴边默认改为关闭**：一松手就弹到边上，下次还得重新找

### 震动
- 上一版"没落地"：15~22ms 的震动很多机器根本感觉不到。
  现在时长 30ms 起、API 26+ 显式给最大振幅 255
- 每次触发的写日志（搜 `haptic` 可查），开关处机器不支持会直接写明

### 修复
- **轻点球会挪球**（2.2 引入的回归）：抬手分支把"轻点"也当成"放大结束"，每次点读球都平移半个球径并存盘
- **按住球时被关开关会崩服务**：holdTask 延时到点时球已被隐藏，view 为 null
- **切页后不回到顶部**：从"球"页滚到底再切"朗读"，会落在新页面中段
- **高亮条动画刚起步就被掐断**：改字号触发布局，布局回调又把动画 cancel 掉
- versionCode 6 / versionName 2.3

## 2.2

界面调整，都是"重复"和"顺手"的问题。

- **删掉顶部标题栏**：`Theme.Material` 自带一条只有应用名的 ActionBar，
  下面又有一个同样写着名字的横幅，两行字占掉一屏的十分之一
- **删掉品牌横幅**：同上。版本号挪到底部一行小字（`看得清 2.2 · 不联网，不上传`）
- **三个页签移到底部**：原来夹在状态卡和正文中间，既不像导航也不像内容，
  切页还得先滚回顶部。现在固定在屏幕底部，高度 48dp，一只手够得着
- **开关按钮改看事实**：原来按钮文字跟着设置项走 —— 第一次装好、无障碍都还没开，
  它就显示"关闭悬浮球"，点下去反而把它关了。
  现在按"服务在跑 + 球真的挂在屏幕上"判断：
  没开无障碍 → `去开启无障碍服务`；有球 → `关闭悬浮球`；没球 → `开启悬浮球`
  （顺带把重复的"去开启无障碍服务"小按钮删了）
- versionCode 5 / versionName 2.2

## 2.1.1

针对"球的图标一直停在两竖（朗读中），点也不变"的兜底。

`两竖` 就是朗读态。这个状态只有语音引擎回调"读完"才会退出，而引擎是会失约的
（被系统冻结、语音数据没装、第三方引擎吞回调）。之前没有超时，一旦不回调，
球就永远停在那儿。

- **朗读看门狗**：每次朗读按字数和语速算一个上限（400ms/字 + 8 秒，最多 10 分钟），
  到点无论引擎说没说"读完"，都强制回到待命
- **引擎不回传 id 时也收尾**：个别第三方引擎不认我们传的 utterance id，
  回调里带不回来。之前这种回调会被当成"旧会话"丢掉 → 永远卡在朗读中；
  现在识别不出 id 就按本次结束处理
- 版本号 2.1.1（versionCode 4）

## 2.1

这一版只修 bug、加震动、改名。**核心交互没动**：还是「按住球放大、轻点球再点字朗读」。

### 修复

**1. 源码编译不过（最严重）**
`TextGrabber.isChrome()` 里写了三个 Android 里不存在的常量：
`TYPE_STATUS_BAR`、`TYPE_NAVIGATION_BAR`、`TYPE_MAGNIFICATION_OVERLAY`。
Android 只有一个 `TYPE_SYSTEM` 同时代表状态栏和导航栏。改成 `TYPE_SYSTEM` 后编译通过。
（项目自带的三个 Python 镜像脚本全绿也发现不了这个 —— 它们只验逻辑，不验 API。）

**2. 长文章点了没声音**
`TextToSpeech` 单次上限 4000 字，超了 `speak()` 直接返回 ERROR，
但代码忽略了返回值，界面照样进入"朗读中"：球变橙、没有声音。
现在按标点把长文本切成 ≤3600 字的几段排队朗读，并把引擎的返回值如实报上来。

**3. 读两个字就没声了**
点球停止后会排一个 1.5 秒后的兜底重建；如果这中间又开始读新的一句，
兜底会把新朗读整个 release 掉。现在新朗读一开始就撤掉这个兜底。

**4. 打开 App 会打断正在进行的朗读**
两处原因：
- `TtsManager.init()` 无条件重建引擎；
- 引擎/音色下拉框每次 `onResume` 都会触发一次"选中第一项"，于是保存 + 重连。

现在 `init()` 已有可用实例就直接复用；下拉框能区分"程序设置"和"用户真的换了"。

**5. 球的位置记不住**
贴屏幕左边时窗口 x 是负数，而代码拿 `-1` 当"没存过位置"的哨兵 ——
重启后球自己跑回右边。改用"这两个键存过没有"来判断。

**6. 轻点球会把球弹到边上**
"松手贴边"的逻辑连轻点也走了：球停在中屏时，点一下去读字，球却自己飞到边上。
现在只有真正拖动过才重新落位。

**7. 引擎初始化失败后只能重启 App**
现在点球会重试一次（3 秒内不重复）；另外如果保存的引擎已经被卸载，
启动时自动退回系统默认引擎，不再每次都必然失败。

### 新增

- **震动反馈**（「球」页可开关，默认开）
  轻点进选字态：两下短震；开始朗读：一下稍长；读不到字：一记长震。
  低视力看不清球有没有变色，靠这个确认点上了。这是全项目第一次引入震动，之前一行都没有。

- **改名：球球 → 看得清**
  包名 `com.floating.combo` 不变，已安装的用户可以直接覆盖升级，设置不丢。
  改名的原因是"球球"搜不到 —— 用户搜的是"看不清""字太小""放大"。

- `verify_speak.py`：长文本切段的回归自检（不吞字、不重字、每段不超上限）。

### 构建

这台机器上装了 JDK 17 + Android SDK 30 / build-tools 30.0.3，
可以直接出包：`bash build_apk.sh`（aapt2 → javac → d8 → zipalign → apksigner）。
版本号从 `app/build.gradle` 读，产物直接落到 `apk/看得清-<版本>.apk`。

### 关于旧版本

**每个版本的安装包都留在 `apk/` 里，不覆盖、不删除。**
2.0（原名「球球」）也在，出问题可以退回。

---

## 2.0

- 三 Tab 界面（朗读 / 放大 / 球），深色主题
- 球四态绘制，放大时按 1/s 反向缩放抵消系统放大
- 多窗口抓字、可见性过滤、阅读顺序、精确到句、续读
- TTS 引擎/音色枚举与切换，语速音调可调
- 诊断与日志（可导出到下载目录）

## 1.0

- 悬浮球 + 按住放大 + 点字朗读 的基本形态
