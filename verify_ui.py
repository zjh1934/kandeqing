"""
3.9.25 UI 自检：对齐 FluxDown 的设计语言 + 保留既有功能门禁。

静态断言：浅冷灰底 / 纯白大圆角卡片 / 图标方块 / 超大页标题 / 悬浮胶囊导航 /
开关自绘轨道、明朗七色、实心不透明、对比描边、绿球、安装包拼音命名、
层级常量、试听归组、版本号、订阅资产名、预览渲染器与 Theme 同源。两遍全绿才算过。
"""
import io, os, re, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
J = os.path.join(ROOT, "app", "src", "main", "java", "com", "floating", "combo")
CASES = []
def case(n):
    def d(f): CASES.append((n, f)); return f
    return d
def rd(p): return io.open(os.path.join(J, p) if not p.startswith((".","/")) else os.path.join(ROOT,p), encoding="utf-8").read()

@case("明朗七色：高饱和，清釉灰调全清")
def c_palette():
    t = rd("Prefs.java")
    new = ["0xFFFFFFFF","0xFF1E7BFF","0xFF00C48C","0xFFFFA51F",
           "0xFFFF5A5F","0xFFA855F7","0xFF00B8D4"]
    old = ["0xFFF4F7FA","0xFF6FA8CF","0xFF79C2AE","0xFFE0B873",
           "0xFFE08E86","0xFF9C90D8","0xFF6E8B9B"]
    names = ["雪白","电蓝","翠绿","琥珀","珊瑚","亮紫","青碧"]
    return (all(x in t for x in new) and not any(x in t for x in old)
            and all(n in t for n in names)), ""

@case("不透明度 100% 真正不透明：实心盘 + 短柔边")
def c_opaque():
    t = rd("BallArt.java")
    return ("argb(alpha, rgb)" in t
            and "0.80f, 0.94f, 1f" in t
            and "0.90f * alpha" not in t
            and "0.46f * alpha" not in t
            and "edgeOf(rgb)" in t
            and "EDGE_DARK" in t), ""

@case("对比描边 + 朗读底环 + 竖线/点阵双色可见")
def c_outline():
    t = rd("BallArt.java")
    return ("p.setColor(argb(alpha, edge));" in t
            and "p.setStrokeWidth(r * 0.20f);" in t
            and "pass == 0 ? EDGE_DARK : rgb" in t
            and "argb(a * alpha, EDGE_DARK)" in t
            and "Paint.Style.STROKE" in t), ""

@case("绿球提亮 + 白边")
def c_green():
    t = rd("ClipBallView.java")
    return ("0xFF00B578" in t and "0xFF00966A" in t
            and "rim.setColor(Color.WHITE)" in t
            and "r * 0.93f" in t), ""

@case("FluxDown 色板：浅冷灰底 / 纯白卡片 / 浅蓝图标底 / 蓝强调")
def c_accent():
    t = rd("Theme.java")
    light = t[t.find("} else {"):]
    want = ["BASE = 0xFFF6F8FB", "RAISED = 0xFFFFFFFF",
            "ICON_BG = 0xFFF1F5FB", "DIVIDER = 0xFFEDF0F5",
            "ACCENT = 0xFF2F6BFF", "ACCENT_SOFT = 0xFFE8F0FF",
            "TEXT = 0xFF171B22", "TEXT_2 = 0xFF8A93A0",
            "SUCCESS = 0xFF00B578"]
    miss = [x for x in want if x not in light]
    return ("0xFF6FA8CF" not in t and "0xFF3F6FA8" not in t
            and "0xFF5B8DFF" in t and not miss), miss

@case("安装包统一拼音版本号命名")
def c_filename():
    w = io.open(os.path.join(ROOT,".github","workflows","build-apk.yml"),encoding="utf-8").read()
    b = io.open(os.path.join(ROOT,"build_apk.sh"),encoding="utf-8").read()
    return ("kandeqing-v$VER.apk" in w and "kandeqing-v$VER.apk" in b
            and "apk/看得清-$VER.apk" not in w and "apk/看得清-$VER.apk" not in b
            and 'NAME="kanqing-$VER.apk"' not in w), ""

@case("大留白层级：组距 / 大圆角 / 图标方块 / 行高 / 滑块不再被裁")
def c_density():
    t = rd("Theme.java")
    want = ["GAP_GROUP = 18","CARD_R = 20","TILE_R = 12","TILE = 40",
            "TITLE_XL = 32","CARD_PAD = 16","HIT = 48",
            "ROW_SELECT = 56","ROW_SWITCH = 56","ROW_ACTION = 56",
            "ROW_SLIDER = 64","ROW_CHIPS = 64","ROW_QR = 140","NAV_H = 62"]
    miss = [x for x in want if x not in t]
    return not miss, miss

@case("字号层级拉开：超大页标题 / 正文 16 / 说明 12 / 组标题 13")
def c_type():
    t = rd("Ui.java")
    return ("return text(c, s, 16, Theme.TEXT, false);" in t
            and "return text(c, s, 12, Theme.TEXT_2, false);" in t
            and "text(c, title, 13, Theme.TEXT_2, true)" in t
            and "text(c, s, Theme.TITLE_XL, Theme.TEXT, true)" in t
            and "hlp.topMargin = dp(c, 18);" in t
            and "dp(c, 2), dp(c, 12)" not in t), ""

@case("四个页面都有大标题 + 状态卡指向右下角 + + 试听归组")
def c_page():
    t = rd("MainActivity.java")
    titles = ['Ui.pageTitle(this, "朗读")', 'Ui.pageTitle(this, "放大")',
              'Ui.pageTitle(this, "悬浮球")', 'Ui.pageTitle(this, "更多")']
    return (all(x in t for x in titles)
            and "Ui.iconTile(this, " in t
            and "两个独立小球 · 右下角 + 一键开关" in t
            and "已连接" in t
            and "复制后点绿球最稳 · 自动读受系统限制 · 不联网不记内容" in t
            and 'Ui.group(this, "声音",\n                spEngine, spVoice, spScope, btnTry)' in t
            and "page.addView(btnTry, Ui.lp" not in t
            and t.count("btnTry = Ui.primaryButton") == 1), ""

@case("滑块不再被固定行高裁切（3.9.21 回归点）")
def c_slider():
    t = rd("Ui.java")
    seg = t[t.find("public static LinearLayout sliderRow"):t.find("public static LinearLayout switchRow")]
    return ("WRAP_CONTENT" in seg
            and "setMinimumHeight(dp(c, Theme.ROW_SLIDER))" in seg
            and "dp(c, 36)" in seg
            and "rowLp(c, Theme.ROW_SLIDER)" not in seg), ""

@case("下拉主行不再被固定行高裁切，展开菜单完整")
def c_select():
    t = rd("Ui.java")
    seg = t[t.find("public SelectRow(Context"):t.find("public void setItems")]
    return ("WRAP_CONTENT" in seg
            and "row.setMinimumHeight(dp(c, Theme.ROW_SELECT))" in seg
            and "rowLp(c, Theme.ROW_SELECT)" not in seg), ""

@case("第四选项卡接回诊断与日志：查看/复制/导出/刷新/清空")
def c_log():
    t = rd("MainActivity.java")
    seg = t[t.find("private LinearLayout pageMore()"):]
    return ('Ui.group(this, "诊断与日志", logSection())' in seg
            and "private LinearLayout logSection()" in t
            and "private void refreshLog()" in t
            and "Log.content()" in t
            and "Log.export(MainActivity.this)" in t
            and "Log.clear()" in t
            and "Log.recent()" in t
            and "Ui.smallButton" in t), ""

@case("音色接线：空列表不静默、切换即 apply 且有反馈")
def c_voice():
    t = rd("MainActivity.java")
    return ("voices.isEmpty()" in t
            and "TtsManager.applyVoice(name)" in t
            and "已切换音色" in t
            and "TtsManager.saveVoice(MainActivity.this, name)" in t
            and "else if (TtsManager.isReady())" in t), ""

@case("独立 + FAB 是悬浮球唯一开关，业务电路一条不少")
def c_fab():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    t = rd("Theme.java")
    checks = {
        "FAB 组件存在": "public static final class FabBall extends android.widget.FrameLayout" in u,
        "PLUS 图标": "public static final int PLUS = 21" in u and "kind == PLUS" in u,
        "开态蓝底白加号": "v ? Theme.ACCENT : Theme.RAISED" in u
                     and "v ? Theme.ON_ACCENT : Theme.TEXT_3" in u,
        "运行角标随状态": "dot.setVisibility(v ? View.VISIBLE : View.GONE)" in u,
        "浮起阴影": "setElevation(dp(c, 4))" in u,
        "尺寸常量": "FAB = 56" in t and "FAB_R = 28" in t,
        "点击切换": "setBallOn(!prefs.ballOn());" in m and "refreshStatus();" in m,
        "无障碍校验没丢": '"球要挂在无障碍服务上，先去把它打开"' in m
                    and '"服务被系统停掉了，去无障碍里关一次再开"' in m,
        "服务刷新没丢": "ComboService.refresh();" in m and "ComboService.isRunning()" in m,
        "设置/回读没丢": "prefs.setBallOn(false)" in m and "prefs.setBallOn(true)" in m,
        "回环保护没丢": "syncSwitch" in m and "fabBall.setOn(acc && prefs.ballOn());" in m,
        "状态卡不再重复开关": "tvConn.setVisibility" in m and "Ui.makeSwitch(this)" not in m,
        "设置页开关仍用工厂": "makeSwitch(c)" in u and "switchRow" in u,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("版本 3.9.25 / versionCode 55")
def c_ver():
    g = io.open(os.path.join(ROOT,"app","build.gradle"),encoding="utf-8").read()
    return ("versionCode 55" in g and 'versionName "3.9.25"' in g), ""

@case("对齐 FluxDown：图标方块 / 悬浮胶囊导航 / 胶囊按钮 / 分组卡片")
def c_fluxdown():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    checks = {
        "图标方块工厂": "public static View iconTile(Context c, String label)" in u,
        "图标按标签映射": "public static int glyphFor(String label)" in u
                        and "GlyphView.SPEAKER" in u and "GlyphView.CLIP" in u,
        "线性图标扩展": all(("public static final int %s" % k) in u
                        for k in ["SPEAKER","SLIDER","CLIP","PALETTE","SETTINGS",
                                  "DOC","SHIELD","SEARCH","POWER","LINK","BELL"]),
        "每行都带图标": all(x in u for x in
                      ["row.addView(iconTile(c, labelText), tileLp(c));",
                       "r.addView(iconTile(c, label), tileLp(c));"]),
        "分组标题去掉蓝竖条": "View bar = new View(c);" not in u
                        and "hlp.leftMargin = dp(c, 6);" in u,
        "白卡片大圆角": "dp(c, Theme.CARD_R)" in u and "CARD_R = 20" in rd("Theme.java"),
        "胶囊主按钮": "dp(c, 26), 0, 0" in u,
        "四 tab 胶囊导航": 'Theme.rounded(Theme.RAISED,\n                Ui.dp(this, 24), Theme.DIVIDER' in m
                    and "wrap.setBackgroundColor(Theme.BASE);" in m
                    and "View line = new View(this);" not in m,
        "FAB 与胶囊是兄弟且分离": "wrap.setOrientation(LinearLayout.HORIZONTAL);" in m
                          and "nlp.rightMargin = Ui.dp(this, 12);" in m
                          and "wrap.addView(navRow, nlp);" in m
                          and "wrap.addView(fabBall);" in m
                          and "navRow.addView(fabBall" not in m,
        "选中态浅蓝圆角": "dp(c, 18), 0, 0" in u,
        "留白加大": "int p = Ui.dp(this, 20);" in m,
        "业务电路不动": "syncSwitch" in m and "prefs.setBallOn" in m
                   and "ComboService.refresh()" in m,
    }
    bad = [k for k,v in checks.items() if not v]
    return not bad, bad

@case("预览渲染器与 Theme 深浅同源，且 14 张预览图都已产出")
def c_preview():
    r = os.path.join(ROOT, "tools", "render_ui.py")
    if not os.path.exists(r):
        return False, "缺 tools/render_ui.py"
    t = io.open(r, encoding="utf-8").read()
    names = ["ui_3925_read.png", "ui_3925_zoom.png", "ui_3925_ball.png",
             "ui_3925_more.png", "ui_3925_all.png", "ui_3925_before_after.png",
             "ui_3925_dark_read.png", "ui_3925_dark_zoom.png",
             "ui_3925_dark_ball.png", "ui_3925_dark_more.png",
             "ui_3925_dark_all.png", "ui_3925_themes.png",
             "ui_3925_fab.png", "ui_3925_dark_fab.png"]
    missing = [n for n in names
               if not os.path.exists(os.path.join(ROOT, "docs", "preview", n))]
    return ("check_tokens()" in t and "TOKEN_EXPECT" in t
            and "DARK_EXPECT" in t and "def set_palette" in t
            and "VIEW_H = 900" in t and "def check_tokens" in t
            and not missing), missing

@case("设置页开关有自绘椭圆胶囊轨道，不再靠 tint 染色")
def c_switch_track():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    t = rd("Theme.java")
    seg = u[u.find("public static Switch makeSwitch"):u.find("public static LinearLayout switchRow")]
    checks = {
        "共用工厂": "public static Switch makeSwitch(Context c)" in u,
        "自绘 track": "setTrackDrawable(track)" in seg and "StateListDrawable track" in seg,
        "自绘白色圆钮": "setThumbDrawable(thumb)" in seg and "GradientDrawable.OVAL" in seg,
        "胶囊圆角": "setCornerRadius(h / 2f)" in seg,
        "开态实心蓝": "on.setColor(Theme.ACCENT)" in seg,
        "关态明确灰": "off.setColor(Theme.TRACK)" in seg and "0xFFB8C2D1" in t and "0xFF55606F" in t,
        "不再挖空轨道": "setSplitTrack(false)" in seg,
        "不再 tint 染色": "setThumbTintList(null)" in seg and "setTrackTintList(null)" in seg
                        and "new ColorStateList" not in u and "setThumbTintList(new" not in m,
        "尺寸常量": all(x in t for x in ["SWITCH_W = 48","SWITCH_H = 28","SWITCH_THUMB = 22"]),
        "主开关已搬去独立 FAB": "Ui.FabBall" in m
                          and "swBall" not in m
                          and "Ui.makeSwitch(this)" not in m,
        "整行可点": "r.setOnClickListener" in u[u.find("public static LinearLayout switchRow"):u.find("public static LinearLayout actionRow")],
        "回调电路不动": "cb.on(on)" in u and "syncSwitch" in m,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("订阅资产仍为固定名 kandeqing-latest.apk")
def c_subscribe():
    w = io.open(os.path.join(ROOT,".github","workflows","build-apk.yml"),encoding="utf-8").read()
    return "kandeqing-latest.apk" in w, ""

@case("订阅源包含全部历史版本，不是单条目覆盖")
def c_feed_multi():
    t = io.open(os.path.join(ROOT,"tools","make_feed.py"),encoding="utf-8").read()
    a = io.open(os.path.join(ROOT,"docs","subscribe.atom"),encoding="utf-8").read()
    return ("for name in sorted(os.listdir(apk_dir))" in t
            and "LATEST_ALIAS" in t
            and "items.sort" in t
            and "rel=\"enclosure\"" in a
            and a.count("<entry>") >= 30
            and a.count("kandeqing-v") >= 30
            and "看得清-" not in a
            and "releases/tag/" not in a), ""

def run_once():
    bad = 0
    for n, fn in CASES:
        ok, det = fn()
        bad += 0 if ok else 1
        print(("PASS" if ok else "FAIL"), "-", n, "" if ok else ("-> %r" % (det,)))
    return bad

def main():
    total = 0
    for i in range(2):
        print("===== 第 %d 遍 =====" % (i+1))
        total += run_once()
    if total: raise SystemExit("UI 自检失败 %d 项" % total)
    print("UI 配色与层级自检两遍全部通过 \u2705")
if __name__ == "__main__": main()

