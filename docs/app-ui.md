# 看得清 · App 内 UI 设计说明（3.9.25）

> 这份文档记录 **Android 设置界面** 的重做依据，和 [主页设计说明](design.md) 分开：
> 那个是 GitHub Pages 的 HTML 落地页，这个是 `Ui.java` / `Theme.java` / `MainActivity.java`
> 用代码画出来的原生界面。改 App UI 之前先读它。

---

## 一、参照的是什么

用户给了 6 张界面截图（一个下载器 App）：账户页、新建下载底部弹层、设置页、
设备页、订阅源页、下载页。喜欢的是它的**前端交互与视觉层级**，要求「我们 UI 要对齐这一边」。

逐张看完，抽出来的不是某个配色，而是一套可复用的设计语言：

| 维度 | 截图里的做法 | 我们改前 | 我们改后 |
|---|---|---|---|
| 背景 | 极浅冷灰 `#F6F8FB`，卡片纯白 | 纯白 / 深灰直给，层次靠线 | 冷灰底 + 纯白卡片，靠底色分层 |
| 卡片 | 大圆角约 20dp，行间 1px 细线 | 12dp 圆角、密排 | 20dp 圆角、16dp 内缩分割线 |
| 分组标题 | 卡片**外**的灰色小字，无装饰条 | 蓝色竖条 + 小字，贴在卡片上 | 纯灰 13sp，左侧 6dp，上留白 18dp |
| 行 | 左侧 40dp 圆角图标方块 + 线性图标 | 无图标，只有文字 | 每行自带 `iconTile()` |
| 页面标题 | 34~36sp 超粗黑，顶部大留白 | 无页面标题 | `pageTitle()` 32sp 粗体 |
| 文字层级 | 主标题 17~18sp / 副标题 13~14sp 灰 | 正文 13 / 说明 11，挤在一起 | 标题 32 / 正文 16 / 说明 12 / 组标题 13 |
| 按钮 | 实心蓝胶囊 + 描边胶囊次按钮 | 14sp 小圆角方块 | 16sp 实心蓝胶囊 / 14sp 描边胶囊 |
| 底部导航 | **四个 tab 在一条悬浮白胶囊里**，胶囊**外右侧另有一个独立蓝色圆 + FAB**，两者不相连 | 贴底全宽白条 + 顶部分割线 | 252dp 胶囊 + 12dp 间隙 + 56dp 独立 FAB |
| 状态 | 绿点 + 「已连接」 | 只有小绿点 | 状态卡右侧绿点「已连接」，无开关 |
| 统计 | 三列大数字卡片，竖线分隔 | 无 | 延续主页数字条的做法 |

**没抄的**：账户登录、云同步、多设备配对、下载队列、磁力链接 —— 那些是下载器的业务，
我们只取视觉与交互骨架，不搬功能。

---

## 二、设计 token（`Theme.java`）

浅色（主用）：

| Token | 值 | 用途 |
|---|---|---|
| `BASE` | `#F6F8FB` | 页面背景 |
| `RAISED` | `#FFFFFF` | 卡片、导航胶囊 |
| `OVERLAY` / `ICON_BG` | `#F2F5FA` / `#F1F5FB` | 次级面、图标方块底 |
| `DIVIDER` | `#EDF0F5` | 行间细线、描边 |
| `ACCENT` | `#2F6BFF` | 主按钮、值、图标、选中态 |
| `ACCENT_SOFT` | `#E8F0FF` | 导航选中底 |
| `TEXT` / `TEXT_2` / `TEXT_3` | `#171B22` / `#8A93A0` / `#AEB6C2` | 主文 / 说明 / 箭头 |
| `SUCCESS` | `#00B578` | 状态绿点 |
| `TRACK` / `SWITCH_EDGE` | `#B8C2D1` / `#93A0B2` | 开关关态胶囊底与描边 |

深色主题有一套对应值（`BASE #0E1116`、`RAISED #171C24`、`ACCENT #5B8DFF`…），
`prefers` 由系统夜间模式驱动。

尺寸：

| Token | 值 | 改前 |
|---|---|---|
| `CARD_R` | 20 | 12 |
| `TILE_R` / `TILE` | 12 / 40 | 无 |
| `TITLE_XL` | 32 | 无 |
| `GAP_GROUP` | 18 | 8 |
| `CARD_PAD` | 16 | 12 |
| `HIT` | 48 | 44 |
| `ROW_SELECT` / `ROW_SWITCH` / `ROW_ACTION` | 56 | 44 |
| `ROW_SLIDER` / `ROW_CHIPS` | 64 | 48 / 56 |
| `NAV_H` | 62 | 无 |
| `SWITCH_W/H/THUMB` | 48 / 28 / 22 | 3.9.24 已定，保留 |

---

## 三、组件（`Ui.java`）

- `pageTitle()` — 32sp 粗体页标题，四个页面各一个。
- `iconTile()` + `tileLp()` — 40dp 圆角方块，内含 20dp 线性图标。
- `glyphFor(label)` — 标签关键词 → 图标类型映射；`GlyphView` 扩展 11 种线性图标
  （喇叭 / 滑杆 / 剪贴板 / 调色 / 齿轮 / 文档 / 盾 / 搜索 / 电源 / 链接 / 铃），
  尺度 `0.22 → 0.30` 让 20dp 里看得清。
- `group()` — 灰色组标题（无蓝竖条） + 白色大圆角卡片 + 16dp 内缩分割线。
- `SelectRow` / `sliderRow` / `switchRow` / `actionRow` / `plainRow` — 全部自带图标方块。
  `sliderRow` 改成「图标 + 纵向内容（标签/值 + 滑块）」两段式，杜绝 3.9.21 那次裁切。
- `primaryButton()` / `smallButton()` — 蓝实心胶囊 / 白底描边胶囊。
- `navItem()` — 选中态浅蓝圆角胶囊。
- `makeSwitch()` — 3.9.24 的自绘胶囊轨道，原样保留。

`MainActivity.java`：四个页面加 `pageTitle`；`masterControl()` 改成图标方块 +
主标题「悬浮球」+ 副标题「两个独立小球 · 右下角 + 一键开关」+ 绿点「已连接」的状态卡
（**不再放开关**）；`bottomNav()` 改成水平布局：左侧 252dp 悬浮胶囊（白胶囊）装四个 tab，右侧
`Ui.FabBall` 独立 56dp 蓝色圆 + 按钮，中间 12dp 间隙，`setElevation(4dp)` 浮起。

**这是整套设计的精髓，别再抹平**：+ 不是第五个 tab，不和胶囊连成一体；
它是悬浮球的**唯一**开关。点击走 `setBallOn(!prefs.ballOn())` → `refreshStatus()`，
`FabBall.setOn()` 更新开 / 关两态（蓝底白 + 带绿点 / 白底描边灰 +）。
原来 `swBall` 的 `OnCheckedChangeListener` 整段逻辑一字不漏搬进 `setBallOn(boolean)`：
`prefs.setBallOn`、`ComboService.refresh()`、`accOn()` 校验、
`ComboService.isRunning()` 校验、`openAccSettings()`、`postRefresh`、
`syncSwitch` 回环保护全部保留。`Ui.makeSwitch()` 仍供设置页十来个开关使用，没有删。

---

## 四、绝对没动的东西

这是硬约束，比好看重要：

- 所有 `OnToggle` / `OnSelected` / `OnValue` 回调、`syncSwitch`、`Prefs` 读写
- 无障碍开关流程、`openAccSettings()`、`refreshStatus()`、`ComboService.refresh()`
- TTS 引擎与音色接线、试听、读多少
- 抓字链路、放大、球心恒等触点、四态形态、两个独立球、剪贴板链路、诊断日志
- `strings.xml` 界面文案、零 INTERNET 权限、固定签名

改的只有「怎么画」，没有「做什么」。

---

## 五、预览渲染器

`tools/render_ui.py` 用 PIL 代码自绘预览，**不是真机截图、不是生图模型**。
开头 `check_tokens()` 从 `Theme.java` 读回色值校验，保证图和代码不会悄悄漂移。

```bash
python3 tools/render_ui.py
```

浅色产出 7 张（含 `ui_3925_fab.png` 独立 FAB 两态说明）：`ui_3925_read.png` / `ui_3925_zoom.png` / `ui_3925_ball.png` /
`ui_3925_more.png`（四个页面）、`ui_3925_all.png`（四页总览）、
`ui_3925_before_after.png`（改前 / 改后对照）。
深色再产出 6 张（含 `ui_3925_dark_fab.png`）：`ui_3925_dark_read/zoom/ball/more.png` 与 `ui_3925_dark_all.png`；
`ui_3925_themes.png` 是同一朗读页的浅深并排，共 14 张图。`set_palette(dark)` 会用
`DARK_EXPECT` 重新绑定色值，`check_tokens()` 同时校验深浅两套 token 与 `Theme.java` 一致。
所有页面统一 `VIEW_H = 900dp` 视口，底部导航固定贴底，短页面下方留背景空白 —— 和真机
「bottomNav 在 ScrollView 之外」一致。

**画出来看过、不合适就改了**，共五轮：

1. 第一版描边圆被 `fill=0` 填成黑心，图标方块和底部导航全变黑球 → `circle()` 支持 `None` 填充。
2. 悬浮导航压住「剪贴板」「行为」组 → 渲染器按内容实际高度裁切，导航画在内容之后。
3. 值与右侧箭头挤在一起、对照图把改后导航裁掉 → 值右对齐内收，对照画布按新图高度定。
4. 补画深色四页时发现四页高度不齐、导航看着「浮在中间」→ 统一 900dp 视口，导航固定贴底。
5. 齿轮图标第一版画成太阳/亮度、第二版画成波浪圆 → 改成 8 个方形凸齿的闭合轮廓，
   `Ui.java` 与渲染器同步，逐张放大确认后定稿。
6. 用户点出「+ 和左边四个选项卡不连在一起」才是精髓 → 第一版把四个 tab 全塞进一条
   320dp 胶囊、顶部又摆一个 Switch，等于抹平了。重做：胶囊收窄到 252dp，
   右侧独立 56dp 蓝色圆 + FAB，中间留 12dp 间隙并加浮起阴影；顶部状态卡删掉开关，
   只留绿点「已连接」。重出预览时发现状态卡仍画着旧 Switch、FAB 两态标签文字重叠、
   说明图底部文字被裁，逐张修掉才定稿。

改完仍在桌面和手机比例、浅色与深色各看一遍才定稿。

---

## 六、防退化门禁

`verify_ui.py` 里与本次相关的断言：

- `FluxDown 色板`：逐条校验浅色 token，并禁止旧清釉色回来。
- `大留白层级`：组距 / 圆角 / 图标方块 / 行高 / 滑块高度，11 个常量逐条点名。
- `字号层级拉开`：标题 32 / 正文 16 / 说明 12 / 组标题 13，且旧的 `dp(c,2),dp(c,12)` 蓝竖条不得回来。
- `四个页面都有大标题`：四个 `pageTitle` 全在，试听仍归「声音」组。
- `对齐 FluxDown`：图标工厂、映射、11 种图标、每行带图标、分组无竖条、白卡片、
  胶囊按钮、悬浮导航、留白加大、**业务电路不动**，12 项逐条校验。
- `独立 + FAB 是悬浮球唯一开关`：13 项逐条校验 `FabBall`、PLUS 图标、开 / 关两态、
   与胶囊分离、以及 `setBallOn` 里业务电路一条不少。
- `预览渲染器与 Theme 同源`：渲染器存在、深浅色值校验存在、14 张图都在。

`verify_pages.py` 会把 `docs/app-ui.md`、两张新预览图、当前版本号一起纳入
`verify_all.py` 10 套三轮 + CI 构建前一步。绿色只证明结构对齐，**不证明好看**；
视觉改动仍要人眼在浅色 / 深色、窄屏 / 宽屏各看一遍。
