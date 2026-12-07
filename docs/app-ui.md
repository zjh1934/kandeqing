# 看得清 · App 内 UI 设计说明（3.9.29）

> 这份文档记录 **Android 设置界面** 的重做依据，和 [主页设计说明](design.md) 分开：
> 那个是 GitHub Pages 的 HTML 落地页，这个是 `Ui.java` / `Theme.java` / `MainActivity.java`
> 用代码画出来的原生界面。改 App UI 之前先读它。
>
> 3.9.25 学到配色、圆角、独立 FAB、底部弹层；3.9.26 收掉大字与常驻卡片、补上左右滑切页；
> **3.9.29 五处清理，页面更整**。下面写的是 3.9.29 定稿。

---

## 一、参照的是什么

用户先后给了 9 张界面截图（下载器 App FluxDown）：账户、新建下载、设置、设备、
订阅源、下载，以及后续补的「切换主机」弹层、BitTorrent 设置、诊断页。
下面把它简称 FluxDown。

**更正**：3.9.26 版这里写过「那个 App 闭源、拿不到源码」，是错的。
FluxDown 完全开源：`https://github.com/zerx-lab/FluxDown`（AGPL-3.0，Rust 引擎 +
Kotlin/Compose Android 端）。3.9.27 真去读了源码，主要是
`mobile/Android/fluxui/src/main/java/com/fluxdown/fluxui/overlay/FluxSheet.kt`
和 `mobile/Android/app/src/main/java/com/fluxdown/app/feature/devices/AddHostSheet.kt`。
之前只对着截图猜交互，这次按源码参数对齐（见第三节）。

逐张看完抽出来的设计语言：

| 维度 | 截图里的做法 | 3.9.25（错） | 3.9.26 |
|---|---|---|---|
| 页面标题 | 设置页有大字，但**参数页没有**；切换靠底部导航 | 每页都顶一个 32sp 超大「朗读 / 放大 / 悬浮球 / 更多」 | **全删**，靠底部导航选中态识别当前页 |
| 常驻卡片 | 没有；状态是列表里的一行 | 每页顶部都挂一张「悬浮球 + 无障碍权限」大卡，像尚方宝剑 | **收进「更多 → 设置」**，四页顶部都干净 |
| 图标 | 只有导航实体行和动作行有；参数/开关/状态行全无 | 每行塞 40dp 方块，且多个滑块映成同一个图标 | 3.9.25 已砍到只剩状态卡一个；3.9.26 **连最后一个也删**，相关三个方法一并删 |
| 卡片 | 大圆角约 20dp，行间 1px 细线 | 已达 | 保持 |
| 分组标题 | 卡片外灰色小字，无装饰条 | 已达 | 保持 |
| 文字层级 | 主 17~18 / 副 13~14 灰 | 已达 | 保持 |
| 按钮 | 实心蓝胶囊 + 描边胶囊 | 已达 | 保持 |
| 无障碍 / 权限 | 一条：左标题 + 灰副标题 + 右侧小胶囊 | 3.9.25 已改成一条行，但还挂在每页顶部 | 一条行，放进「设置」模块 |
| 底部导航 | 四 tab 悬浮胶囊（白胶囊）+ 右侧独立圆按钮，不相连 | 已达 | 保持；红绿球仍是**唯一**开关 |
| 折叠菜单 | 底部弹层：`detent=Wrap` 按内容量高度 / 24dp 把手整体可下拉收起 / X / 浅蓝选中蓝对勾 | 写死 `visible*56`、把手是死装饰、还多一个「取消」 | **按 FluxSheet.kt 改对**，见第三节 |
| **切页交互** | 左右滑动切 tab、切换有轻震动、每页独立滚动位置 | 只能点底部导航，一律滚回顶部 | **左右滑 + 轻震动 + 每页滚动位置保留** |

**没搬的**：账户登录、云同步、多设备配对、下载队列 —— 那是下载器的业务。

---

## 二、3.9.26 具体改动

### 1. 砍大字与常驻卡片
- 删掉 `Ui.pageTitle()` 与四个页面的调用；`Theme.TITLE_XL` 不再用于页标题。
- `masterControl()` 拆成 `ballStateRow()`（只读状态，明确写「开关在右下角，不在这里重复摆」）
  和 `accessRow()`（无障碍权限状态行），只在 `pageMore()` 里出现。
- `onCreate()` 的 root 不再 `addView(masterControl())`，四页顶部只留各自分组。
- 删掉已无任何调用的 `glyphFor()` / `iconTile()` / `tileLp()`，代码继续做减法。

### 2. 更多页模块化
`pageMore()` 重排为四组：
- **设置**：悬浮球状态、无障碍权限、主题分段
- **关于**：版本「看得清 3.9.26 · 零网络权限」、隐私说明、诊断日志（`logSection()`）
- **分享**：一键推荐、复制微信号
- **其他**：左右滑提示、二维码

所有原有控件都还在，没有丢功能、没有重复摆开关。

### 3. 左右滑动切选项卡
`setupSwipe()` 给 `sv` 装 `OnTouchListener` + `GestureDetector`：
- `onFling`：`|dx| > 72dp`、`|vx| > 500` 且 `|vx| > |vy| × 1.3` 才切，向左下一页、向右上一页
- 边界 `next < 0 || next >= pages.length` 直接不切
- **滑块避让**：`ACTION_DOWN` 时按全局可见 Rect 递归 hit-test，落在 `SeekBar` 上整段手势禁用
- **弹层避让**：`Ui.SelectRow.isAnyOpen()` 为真时不切页
- `OnTouchListener` 一律 `return false`，不消费事件，竖向滚动与控件点击照旧
- `switchTab(idx, dir, fromSwipe, force)`：点 tab 与滑动走同一入口；
  首次进入用 `force=true` 重建但不触发震动；切走保存 `scrollPos[curTab]`、切回恢复；
  水平轻微位移给方向感，`Ui.reduceMotion()` 时只保留淡入
- 每次真正切换 `Haptics.tap()` 一次轻震动，受既有「震动反馈」开关控制

### 4. 业务电路零改动
`verify_ui.py` 有 28 项「控件 → 回调 → 存值 → 生效」断言逐条核对：
复制朗读 / 自动朗读、放大球跟着变大、贴边、震动、语速、音调、倍率、触发时长、
大小、不透明度、闲置时、引擎、音色、读多少、试听、主题、诊断日志、恢复默认、
分享、红绿球开关、无障碍行，以及四种行组件的回调桥接、`Prefs`、`ComboService.refresh()`。
`setBallOn(boolean)` 里原有校验、提示、`postRefresh`、`syncSwitch` 回环保护全在。

---

## 三、3.9.29：五处按反馈清理

| 反馈 | 处理 |
|---|---|
| 「调节」两个字删掉 | `pageRead()` 不再有独立「调节」组 |
| 语速和音调上移到读多少下面 | 两个 `sliderRow` 并进「声音」组，紧跟 `spScope`；试听按钮落在该卡片末尾 |
| 「复制后点绿球最稳」这段删掉 | `clipHint` 整个 `TextView` 删除 |
| 更多页「设置」两字删掉 | `Ui.group` 支持 `title == null`，`pageMore()` 传 `null` |
| 更多页第一段两个悬浮球 + 已连接整块删掉 | `ballStateRow()` 整个方法、`tvConn` 字段、`refreshStatus()` 里的可见性切换全删 |

**保留**：`accessRow()`（无障碍权限一条）、主题分段、关于 / 分享 / 其他三模块、
`prefs.setScale(s)` / `setHoldMs(v)` / `setRate(v/100f)` / `setPitch(v/100f)`、
复制朗读两个开关与 `ComboService.refresh()`、`Ui.caption`（别处仍在用）。
`Ui.group` 的无标题分支只跳过标题 `TextView`，卡片与分隔线逻辑不变。

`tools/render_ui.py` 新增 `tidy_before_after()`，画 3.9.28 改前 / 3.9.29 改后两列对照
（含深色版），逐张看完修了两处：① 右列第一版没画出并入声音组的语速音调 → 补齐；
② 底部两列长说明互相重叠 → 拆成各自两行短文案。

## 四、3.9.28：放大页不再有「实时预览」

用户圈出放大页顶部「实时预览」组（示例文字「清晨的阳光落在书页上」+ 右侧蓝色小圈），
一句「删掉，没有意义」。它唯一的作用是拖倍率滑块时把那一行字按比例缩放，
既不能预览真实屏幕内容，也不帮人判断该调多少，还常驻占掉首屏一块。

删干净的范围：`MainActivity.pageZoom()` 的分组与 `zoomPreview.apply(s)` 回调、
字段 `zoomPreview`、`Ui.previewRow()`、整个 `ZoomPreview.java`、
`Theme.ROW_PREVIEW` 常量、AOCI 认知卷里的对应条目。
**保留**：`prefs.setScale(s)`、`prefs.setHoldMs(v)`、「放大时悬浮球跟着变大」开关，
以及 `Theme.OVERLAY / CTRL_R`（别处仍在用）。

`tools/render_ui.py` 新增 `zoom_before_after()`，画 3.9.27 改前 / 3.9.28 改后两列对照，
逐张看完修了两处：底部两列说明文字互相重叠 → 拆成各自两行；说明压住底部导航 → 移到中部空白。

## 五、底部弹层：`FluxSheet.kt` 的 Wrap 与 draggable

源码里三条硬参数，逐条对上：

| 源码 | 含义 | 我们的实现 |
|---|---|---|
| `detent = FluxSheetDetent.Wrap`（默认）、`fill = detent != Wrap`、`Constraints(..., 0, maxH)` | 卡片按内容量高度，不写死 | `sheetCard` / `sheetScroll` 全用 `WRAP_CONTENT`，删掉 `visible*56+12` 与「取消」footer；>6 项才封顶屏高 60% |
| `Column(Modifier.draggable(Orientation.Vertical, ...))`，把手容器 `height(24.dp)`、灰条 `38×4.dp` | 把手+标题整体可拖，不只是装饰 | `dragRegion` = 24dp `handleBox` + `head`，整体 `OnTouchListener` |
| `dismissPx=90.dp`、`flingPx=600.dp/s`，`raw<0` 时 `/5f` 阻尼，未达阈值 `animate(raw,0f)` | 下拉收起 / 上拖阻尼 / 回弹 | `dp(c,90)`、`dp(c,600)`、`dy>=0 ? dy : dy/5f`、`translationY(0f)` 回弹 |

另外：全屏半透明遮罩是源码 `Box(Modifier.fillMaxSize())` 的原设计，**不是 bug**；
我们让 `ColorDrawable.setAlpha` 随下拉渐隐，底层页面一直看得见。打开与收起各一次
`Haptics.tap()` 对应源码 `gestureStart()` / `gestureEnd()`；X、点遮罩、拖够都走同一个
`dismissSheet()`，带防重入与 `reduceMotion` 直通。

## 六、设计 token（`Theme.java`）

浅色主用：`BASE #F6F8FB` / `RAISED #FFFFFF` / `DIVIDER #EDF0F5` /
`ACCENT #2F6BFF` / `ACCENT_SOFT #E8F0FF` / `SUCCESS #00B578` /
`DANGER #DC2626` / `SCRIM #66000000`；深色有一套对应值，由系统夜间模式驱动。

尺寸：`CARD_R 20` / `TITLE_XL 32`（保留常量但不再用于页标题）/ `GAP_GROUP 18` /
`ROW_SELECT·SWITCH·ACTION 56` / `ROW_SLIDER 64` / `NAV_H 62` / `FAB 56`。

---

## 七、预览渲染器

`tools/render_ui.py` 用 PIL 代码自绘预览，**不是真机截图、不是生图模型**。
`check_tokens()` 从 `Theme.java` 读回浅深两套色值校验，`set_palette(dark)` 重绑定全局色。
`finish()` 在内容超过 900dp 视口时把画布一起拉长，底部导航永远贴底且不压内容。

```bash
python3 tools/render_ui.py
```

产出 **24 张**：浅色四页 + 总览 + 改前改后 + 红绿两态 + 底部弹层 + **下拉收起过程** +
滑动示意 + 浅深对照；深色对应四页 + 两态 + 弹层 + 下拉收起 + 滑动示意 + 总览。

**画出来看、看到不合适就改了**（3.9.27 这轮修了三处）：
0. 遮罩第一版画成不透明灰，整屏看不见底层页面 → 改真半透明合成；说明文字压住「音调」行 → 移顶部空白区；深色拖动版漏挂 → 补进 `main()`。
1. 四页总览里底部导航的图标和代码里的 `NAV_*` 对不上 → 逐页复核 glyph 分支。
2. 改前/改后对照的「改前」侧还画着旧密排版，**没画出用户骂的那两个东西**
   （32sp 大字、每页常驻状态卡）→ 重画成 3.9.25 真实样子，对照才成立。
3. 更多页内容变长后底部导航盖住「其他」组 → `finish()` 动态视口生效后复查深色版。

---

## 八、防退化门禁

`verify_ui.py` 与 3.9.26 相关：
- `层级收紧`：`pageTitle` / `Theme.TITLE_XL` 不得回来
- `状态与权限不再常驻每页顶部`：`masterControl()` 不得复活，四个模块必须在 `pageMore()` 里
- `左右滑动切选项卡`：14 项校验手势、阈值、滑块避让、弹层避让、边界、统一震动、
  首次进入不震、每页滚动位置、reduceMotion
- `UI 重做后功能电路逐条接回`：28 项
- `预览渲染器与 Theme 深浅同源`：18 张图都在

`3.9.29 五处清理逐条钉死` 12 项断言、`放大页「实时预览」整块删净` 9 项防复活断言、
`按 FluxSheet.kt：Wrap 高度 / 把手可下拉收起 / 90dp 与 600dp/s / 回弹` 11 项断言；
`verify_pages.py` 把本文件、新预览图、当前版本号一起纳入 `verify_all.py` 10 套三轮
+ CI 构建前一步。绿色只证明结构对齐，**不证明好看、也不证明真机手感**；
视觉改动仍要人眼在浅色 / 深色各看一遍，手势与震动只有真机能验。
