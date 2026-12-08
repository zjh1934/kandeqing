"""
3.9.26 UI 自检：收紧层级 / 更多页模块化 / 左右滑切页 + 保留既有功能门禁。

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

@case("层级收紧：禁 32sp 大字页标题，正文 16 / 说明 12 / 组标题 13")
def c_type():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    return ("return text(c, s, 16, Theme.TEXT, false);" in u
            and "return text(c, s, 12, Theme.TEXT_2, false);" in u
            and "text(c, title, 13, Theme.TEXT_2, true)" in u
            and "pageTitle" not in u
            and "pageTitle" not in m
            and "Theme.TITLE_XL" not in u
            and "hlp.topMargin = dp(c, 18);" in u
            and "dp(c, 2), dp(c, 12)" not in u), ""

@case("五处清理：语速音调并组 / 无调节与长说明 / 更多页无设置标题与状态卡")
def c_page():
    t = rd("MainActivity.java")
    seg = t[t.find("protected void onCreate"):t.find("private void setupWindow")]
    more = t[t.find("private LinearLayout pageMore()"):t.find("private LinearLayout logSection()")]
    return ("masterControl()" not in seg
            and "root.addView(masterControl" not in seg
            and "Ui.pageTitle" not in t
            and '"设置"' not in more and "ballStateRow()" not in more
            and 'Ui.group(this, null' in more and "accessRow()" in more
            and '"关于"' in more and '"分享"' in more and '"其他"' in more
            and "两个独立小球 · 右下角红绿球一键开关" not in t
            and "已连接" not in t and "tvConn" not in t
            and "无障碍权限" in t
            and "按住放大、点字朗读都靠它" in t
            and '"✓ 已开启"' in t and '"去开启"' in t and '"去重启"' in t
            and "bAcc" not in t and "tvState" not in t
            and "复制后点绿球最稳 · 自动读受系统限制 · 不联网不记内容" not in t
            and '"调节"' not in t
            and 'Ui.group(this, "声音",\n                spEngine, spVoice, spScope,' in t
            and t.count('Ui.sliderRow(this, "语速"') == 1
            and t.count('Ui.sliderRow(this, "音调"') == 1
            and "prefs.setRate(v / 100f)" in t and "prefs.setPitch(v / 100f)" in t
            and t.count("btnTry = Ui.primaryButton") == 1), ""

@case("按 FluxSheet.kt：Wrap 高度 / 把手可下拉收起 / 90dp 与 600dp/s / 回弹")
def c_sheet_drag():
    u = rd("Ui.java")
    seg = u[u.find("private void openSheet()"):u.find("private void rebuildSheet()")]
    checks = {
        "Wrap 卡片不再写死高度": "WRAP_CONTENT" in seg
                       and "Gravity.BOTTOM" in seg
                       and "visible * 56" not in seg,
        "24dp 可拖动区": "dragRegion" in seg and "dp(c, 24)" in seg
                   and "attachSheetDrag(dragRegion)" in seg,
        "下拉 1:1 跟手 / 上拖 5 倍阻尼": "setTranslationY" in seg
                          and "dy >= 0f ? dy : dy / 5f" in seg,
        "90dp 与 600dp/s 关闭阈值": "dp(c, 90)" in seg
                          and "dp(c, 600)" in seg and "velocity >" in seg,
        "未达阈值回弹": "translationY(0f)" in seg
                  and "setDuration(Theme.DUR_STANDARD)" in seg,
        "遮罩跟随渐隐": "sheetScrim.setAlpha" in seg,
        "收起下滑动画": "withEndAction" in seg and "setExpanded(false)" in seg,
        "触感两端": seg.count("Haptics.tap()") == 2,
        "尊重减少动效": "reduceMotion(c)" in seg,
        "X / 遮罩 / 拖够都走 dismiss": seg.count("dismissSheet()") >= 3,
        "无多余取消 footer": '"取消"' not in seg,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("滑块不再被固定行高裁切（3.9.21 回归点）")
def c_slider():
    t = rd("Ui.java")
    seg = t[t.find("public static LinearLayout sliderRow"):t.find("public static LinearLayout switchRow")]
    return ("WRAP_CONTENT" in seg
            and "setMinimumHeight(dp(c, Theme.ROW_SLIDER))" in seg
            and "dp(c, 36)" in seg
            and "rowLp(c, Theme.ROW_SLIDER)" not in seg), ""

@case("底部弹层：灰遮罩 / 24dp 把手 / 大标题+X / 浅蓝选中+对勾 / Wrap 高度")
def c_select():
    t = rd("Ui.java")
    seg = t[t.find("public SelectRow(Context"):t.find("public static LinearLayout sliderRow")]
    checks = {
        "主行不被裁": "WRAP_CONTENT" in seg and "row.setMinimumHeight(dp(c, Theme.ROW_SELECT))" in seg
                  and "rowLp(c, Theme.ROW_SELECT)" not in seg,
        "不再内联下拉": "menu.setVisibility" not in seg and "rebuildMenu" not in seg,
        "灰遮罩": "Theme.SCRIM" in seg and "ColorDrawable" in seg
                 and "sheet.setBackgroundDrawable(sheetScrim)" in seg,
        "挂到 decor": "decorView()" in seg and "host.addView(sheet" in seg,
        "底部圆角白卡": "Gravity.BOTTOM" in seg and "dp(c, 22)" in seg,
        "24dp 拖动把手": "handleBox" in seg and "dp(c, 38), dp(c, 4)" in seg
                     and "Gravity.CENTER" in seg and "往下拖可收起面板" in seg,
        "大标题与 X": 'text(c, labelText, 20, Theme.TEXT, true)' in seg
                 and "GlyphView.CLOSE" in seg,
        "浅蓝选中项": "Theme.ACCENT_SOFT" in seg and "InsetDrawable" in seg,
        "蓝色对勾": "GlyphView.CHECK" in seg and "setTint(Theme.ACCENT)" in seg,
        "未选中空心圆": "Theme.TRANSPARENT" in seg,
        "不再有多余取消 footer": '"取消"' not in seg,
        "Wrap 高度": "WRAP_CONTENT" in seg and "visible * 56" not in seg
                   and "items.size() > 6" in seg,
        "可拖动区 24dp": "handleBox" in seg and "dp(c, 24)" in seg
                   and "attachSheetDrag(dragRegion)" in seg,
        "选项多时可滚": "ScrollView" in seg and "items.size() > 6" in seg
                   and "heightPixels * 0.6f" in seg,
        "回调没丢": "cb.on(pos)" in seg and "setSelection(pos)" in seg,
        "同时只开一个": "sOpen" in seg and "prev.setExpanded(false)" in seg,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad

@case("第四选项卡接回诊断与日志：查看/复制/导出/刷新/清空")
def c_log():
    t = rd("MainActivity.java")
    seg = t[t.find("private LinearLayout pageMore()"):]
    return ('"关于"' in seg and "logSection()" in seg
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

@case("右下角红绿球是悬浮球唯一开关，业务电路一条不少")
def c_fab():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    t = rd("Theme.java")
    fab = u[u.find("public static final class FabBall"):u.find("public static final class GlyphView")]
    checks = {
        "FAB 是自绘 View": "public static final class FabBall extends View" in fab,
        "绿开红关": "on ? Theme.SUCCESS : Theme.DANGER" in fab,
        "白字开 / 关": '"开" : "关"' in fab and "Theme.ON_ACCENT" in fab,
        "径向渐变发光": "RadialGradient" in fab and "halo" in fab,
        "柔边描边": "rim.setStyle(Paint.Style.STROKE)" in fab,
        "浮起阴影": "setElevation(dp(c, 4))" in fab,
        "尺寸常量": "FAB = 62" in t and "FAB_R = 31" in t
                   and "NAV_H = 62" in t,
        "不再有十字加号": "GlyphView.PLUS" not in fab and "drawRect" not in fab,
        "点击切换": "setBallOn(!prefs.ballOn());" in m and "refreshStatus();" in m,
        "无障碍校验没丢": '"球要挂在无障碍服务上，先去把它打开"' in m
                    and '"服务被系统停掉了，去无障碍里关一次再开"' in m,
        "服务刷新没丢": "ComboService.refresh();" in m and "ComboService.isRunning()" in m,
        "设置/回读没丢": "prefs.setBallOn(false)" in m and "prefs.setBallOn(true)" in m,
        "回环保护没丢": "syncSwitch" in m and "fabBall.setOn(acc && prefs.ballOn());" in m,
        "状态卡整块已删": "tvConn" not in m and "ballStateRow" not in m
                   and "Ui.makeSwitch(this)" not in m,
        "设置页开关仍用工厂": "makeSwitch(c)" in u and "switchRow" in u,
        "与胶囊等高": "Ui.dp(this, Theme.FAB)" in m
                  and "flp.gravity = Gravity.CENTER_VERTICAL;" in m,
        "垂直居中不再底部对齐": "wrap.setGravity(Gravity.CENTER_VERTICAL);" in m
                  and "wrap.setGravity(Gravity.BOTTOM)" not in m,
        "光晕完整不被裁": "wrap.setClipChildren(false)" in m
                  and "wrap.setClipToPadding(false)" in m
                  and "haloR" in u,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("同一页不再出现一模一样的图标堆在一起")
def c_no_dupe_icons():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    # 每一行组件里都不再调用 iconTile；只有状态卡调一次
    per_row = u.count("row.addView(iconTile") + u.count("r.addView(iconTile")
    # 三个动作行各用不同 glyph
    glyphs = ["Ui.GlyphView.SHARE", "Ui.GlyphView.COPY", "Ui.GlyphView.DOC"]
    return (per_row == 0
            and all(g in m for g in glyphs)
            and m.count("Ui.GlyphView.LINK") == 0), {"行内图标调用": per_row}


@case("无障碍权限只占一行，右侧状态胶囊，不再是大蓝按钮")
def c_acc_row():
    m = rd("MainActivity.java")
    seg = m[m.find("private View accessRow()"):m.find("private void setBallOn")]
    checks = {
        "一行": "accRow = new LinearLayout(this);" in seg and "accRow.setMinimumHeight" in seg,
        "主副标题": '"无障碍权限"' in seg and '"按住放大、点字朗读都靠它"' in seg,
        "右侧状态文字": "tvAccState = Ui.text(this," in seg,
        "整行可点": "accRow.setOnClickListener" in seg,
        "无大按钮": "new Button(this)" not in seg and "bAcc" not in seg,
        "无旧状态行": "tvState" not in seg,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("UI 重做后功能电路逐条接回：控件→回调→存值→生效共 28 项")
def c_circuits():
    m = rd("MainActivity.java")
    u = rd("Ui.java")
    p = rd("Prefs.java")
    sv = rd("ComboService.java")
    checks = {
        "复制朗读": 'prefs.setClipRead(on)' in m and 'ComboService.refresh();' in m,
        "复制后自动朗读": 'prefs.setClipAutoRead(on)' in m,
        "放大球跟着变大": 'prefs.setCompensate(!on)' in m,
        "松手后自动贴边": 'prefs.setSnapEdge(on)' in m,
        "震动反馈": 'prefs.setHaptics(on)' in m,
        "语速": 'prefs.setRate(v / 100f)' in m,
        "音调": 'prefs.setPitch(v / 100f)' in m,
        "倍率": 'prefs.setScale(' in m,
        "触发时长": 'prefs.setHoldMs(' in m,
        "大小": 'prefs.setSizeDp(' in m,
        "不透明度": 'prefs.setAlpha(' in m or 'prefs.setOpacity(' in m,
        "闲置时": 'prefs.setIdleAlpha(' in m or 'prefs.setIdle(' in m,
        "语音引擎": 'spEngine.setOnSelected' in m and 'engines' in m,
        "音色": 'TtsManager.applyVoice(name)' in m
              and 'TtsManager.saveVoice(MainActivity.this, name)' in m,
        "读多少": 'spScope.setOnSelected' in m,
        "试听": 'btnTry.setOnClickListener' in m,
        "主题分段": 'Ui.segmentRow(this, prefs.themeMode()' in m
               and 'prefs.setThemeMode(v)' in m and 'Theme.apply(v, systemNight())' in m,
        "诊断日志": all(k in m for k in
                  ['Log.content()','Log.export(MainActivity.this)','Log.clear()','Log.recent()']),
        "恢复默认": m.count('Ui.resetRow(this, new Runnable()') == 2,
        "分享/微信号": m.count('Ui.actionRow(this,') == 3
                  and all(g in m for g in
                          ['Ui.GlyphView.SHARE','Ui.GlyphView.COPY','Ui.GlyphView.DOC']),
        "FAB 开关": 'setBallOn(!prefs.ballOn());' in m and 'refreshStatus();' in m,
        "无障碍行": 'accRow.setOnClickListener' in m and 'openAccSettings();' in m,
        "switchRow 桥接": 'setOnCheckedChangeListener' in u and 'cb.on(on)' in u
                    and 'sw.setChecked(checked)' in u and 'sw.toggle()' in u,
        "SelectRow 桥接": 'cb.on(pos)' in u and 'setSelection(pos)' in u,
        "sliderRow 桥接": 'cb.on(' in u and 'SeekBar.OnSeekBarChangeListener' in u,
        "segmentRow 桥接": 'cb.on(' in u,
        "Prefs 读写": all(k in p for k in
                    ['setClipRead','setClipAutoRead','setRate','setPitch','setScale',
                     'setHoldMs','setSizeDp','setThemeMode','setBallOn']),
        "服务刷新入口": 'static void refresh()' in sv or 'void refresh()' in sv,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("左右滑动切选项卡：手势 / 滑块避让 / 弹层避让 / 边界 / 统一震动")
def c_swipe():
    m = rd("MainActivity.java")
    u = rd("Ui.java")
    checks = {
        "GestureDetector": "new GestureDetector(this" in m
                          and "GestureDetector.SimpleOnGestureListener" in m,
        "onFling 判横向": "onFling(MotionEvent e1, MotionEvent e2" in m
                    and "Math.abs(vx) < Math.abs(vy) * 1.3f" in m,
        "位移阈值": "Math.abs(dx) < Ui.dp(MainActivity.this, 72)" in m,
        "左右都能切": "int dir = dx < 0 ? 1 : -1;" in m and "int next = curTab + dir;" in m,
        "边界不越界": "if (next < 0 || next >= pages.length)" in m,
        "滑块上不抢手势": "private boolean touchOnSeekBar" in m
                  and "private boolean seekBarAt" in m
                  and "swipeArmed = !touchOnSeekBar" in m,
        "弹层打开不切页": "Ui.SelectRow.isAnyOpen()" in m
                   and "public static boolean isAnyOpen()" in u,
        "不消费触摸事件": "return false;" in m and "swipeDetector.onTouchEvent(ev)" in m,
        "切页统一轻震动": "Haptics.tap();" in m and "if (!force) {" in m,
        "首次进入不震": "switchTab(savedTab, 0, false, true);" in m,
        "点 tab 与滑动同一入口": "switchTab(idx);" in m and "switchTab(next, dir, true);" in m,
        "每页滚动位置保留": "scrollPos[curTab] = sv.getScrollY();" in m
                    and "sv.scrollTo(0, restore);" in m,
        "减少动效仍尊重": "Ui.reduceMotion(this)" in m,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("3.9.29 五处清理逐条钉死，且倍率/语速/音调/无障碍回调一条没断")
def c_tidy_3929():
    m = rd("MainActivity.java")
    u = rd("Ui.java")
    checks = {
        "无「调节」分组": '"调节"' not in m,
        "语速音调紧跟读多少": 'spEngine, spVoice, spScope,' in m
                     and 'Ui.sliderRow(this, "语速"' in m
                     and 'Ui.sliderRow(this, "音调"' in m,
        "删剪贴板长说明": "复制后点绿球最稳" not in m and "clipHint" not in m,
        "更多页无「设置」标题": 'Ui.group(this, null' in m,
        "无悬浮球状态卡": "ballStateRow" not in m and "已连接" not in m
                   and "两个独立小球" not in m and "tvConn" not in m,
        "group 支持无标题": "title != null && title.length() > 0" in u,
        "倍率仍存值": "prefs.setScale(s);" in m,
        "触发时长仍存值": "prefs.setHoldMs(v);" in m,
        "语速仍存值": "prefs.setRate(v / 100f);" in m,
        "音调仍存值": "prefs.setPitch(v / 100f);" in m,
        "无障碍行仍在": "accessRow()" in m and '"✓ 已开启"' in m,
        "复制朗读开关仍在": "prefs.setClipRead(on)" in m
                    and "prefs.setClipAutoRead(on)" in m,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("放大页「实时预览」整块删净：无组件 / 无类 / 无常量 / 无文字")
def c_no_zoom_preview():
    m = rd("MainActivity.java")
    u = rd("Ui.java")
    t = rd("Theme.java")
    dead = os.path.join(ROOT, "app", "src", "main", "java",
                        "com", "floating", "combo", "ZoomPreview.java")
    checks = {
        "无实时预览分组": '"实时预览"' not in m,
        "无 ZoomPreview 字段与调用": "ZoomPreview" not in m,
        "无 previewRow 组件": "previewRow" not in u and "previewRow" not in m,
        "无示例文字": "清晨的阳光" not in m and "清晨的阳光" not in u,
        "死类文件已删": not os.path.exists(dead),
        "死常量已删": "ROW_PREVIEW" not in t,
        "倍率回调仍存值": "prefs.setScale(s);" in m,
        "触发时长回调未动": "prefs.setHoldMs(v);" in m,
        "行为组未动": "放大时悬浮球跟着变大" in m,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("App 内「关于」页版本号跟 build.gradle 走，不残留旧版本")
def c_about_version():
    g = io.open(os.path.join(ROOT,"app","build.gradle"),encoding="utf-8").read()
    m = rd("MainActivity.java")
    ver = g.split('versionName "')[1].split('"')[0]
    return ('"看得清 %s · 零网络权限"' % ver) in m \
            and "3.9.26 · 零网络权限" not in m, []


@case("版本 3.9.30 / versionCode 60")
def c_ver():
    g = io.open(os.path.join(ROOT,"app","build.gradle"),encoding="utf-8").read()
    return ("versionCode 60" in g and 'versionName "3.9.30"' in g), ""

@case("对齐 FluxDown：只在状态卡留一个图标 / 无重复图标 / 胶囊导航 / 分组卡片")
def c_fluxdown():
    u = rd("Ui.java")
    m = rd("MainActivity.java")
    checks = {
        "图标方块工厂已删": "iconTile" not in u and "glyphFor" not in u
                     and "tileLp" not in u,
        "线性图标仍够用": all(("public static final int %s" % k) in u
                        for k in ["SHARE", "COPY", "DOC", "CLOSE", "CHECK"]),
        "线性图标扩展": all(("public static final int %s" % k) in u
                        for k in ["SPEAKER","SLIDER","CLIP","PALETTE","SETTINGS",
                                  "DOC","SHIELD","SEARCH","POWER","LINK","BELL"]),
        "不再每行堆图标": u.count("iconTile") == 0
                    and m.count("Ui.iconTile") == 0,
        "纯文字行": "Ui.plainRow(this," in m and "body(c, label)" in u,
        "动作行是蓝色文字+小图标": "text(c, label, 15, Theme.ACCENT, false)" in u
                          and "icon.setBackgroundDrawable(null)" in u
                          and "dp(c, 20), dp(c, 20)" in u,
        "开关行支持灰色副标题": "switchRow(Context c, String label, String sub" in u
                        and "texts.addView(body(c, label));" in u,
        "无障碍权限是一条行不是大按钮": "accRow.setMinimumHeight" in m
                          and "bAcc" not in m and "tvAccState" in m,
        "分组标题去掉蓝竖条": "View bar = new View(c);" not in u
                        and "hlp.leftMargin = dp(c, 6);" in u,
        "白卡片大圆角": "dp(c, Theme.CARD_R)" in u and "CARD_R = 20" in rd("Theme.java"),
        "胶囊主按钮": "dp(c, 26), 0, 0" in u,
        "四 tab 胶囊导航": (lambda nav:
                      'Theme.rounded(Theme.RAISED,\n                Ui.dp(this, 24), Theme.DIVIDER' in nav
                      and "wrap.setBackgroundColor(Theme.BASE);" in nav
                      and "View line = new View(this);" not in nav)(
                      m[m.find("private View bottomNav()"):m.find("private void rebuildNav()")]),
        "FAB 与胶囊是兄弟且分离": "wrap.setOrientation(LinearLayout.HORIZONTAL);" in m
                          and "nlp.rightMargin = Ui.dp(this, 12);" in m
                          and "wrap.addView(navRow, nlp);" in m
                          and "wrap.addView(fabBall, flp);" in m
                          and "navRow.addView(fabBall" not in m,
        "选中态浅蓝圆角": "dp(c, 18), 0, 0" in u,
        "留白加大": "int p = Ui.dp(this, 20);" in m,
        "业务电路不动": "syncSwitch" in m and "prefs.setBallOn" in m
                   and "ComboService.refresh()" in m,
    }
    bad = [k for k,v in checks.items() if not v]
    return not bad, bad

@case("预览渲染器与 Theme 深浅同源，且 24 张预览图都已产出")
def c_preview():
    r = os.path.join(ROOT, "tools", "render_ui.py")
    if not os.path.exists(r):
        return False, "缺 tools/render_ui.py"
    t = io.open(r, encoding="utf-8").read()
    names = ["ui_3929_read.png", "ui_3929_zoom.png", "ui_3929_ball.png",
             "ui_3929_more.png", "ui_3929_all.png", "ui_3929_before_after.png",
             "ui_3929_dark_read.png", "ui_3929_dark_zoom.png",
             "ui_3929_dark_ball.png", "ui_3929_dark_more.png",
             "ui_3929_dark_all.png", "ui_3929_themes.png",
             "ui_3929_fab.png", "ui_3929_dark_fab.png",
             "ui_3929_sheet.png", "ui_3929_dark_sheet.png",
             "ui_3929_sheet_drag.png", "ui_3929_dark_sheet_drag.png",
             "ui_3929_zoom_before_after.png",
             "ui_3929_dark_zoom_before_after.png",
             "ui_3929_tidy_before_after.png",
             "ui_3929_dark_tidy_before_after.png",
             "ui_3929_swipe.png", "ui_3929_dark_swipe.png"]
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

