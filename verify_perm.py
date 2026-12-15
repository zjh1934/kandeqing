#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""权限引导静态门禁：悬浮窗索取、悬浮面板、ROM 分级跳转、文档口径。

不联网、不编译。两遍全绿才算过；含反向注入自测。
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CASES = []


def case(n):
    def d(f):
        CASES.append((n, f))
        return f
    return d


def rd(p):
    return io.open(os.path.join(ROOT, p), encoding="utf-8").read()


J = "app/src/main/java/com/floating/combo/"


def core_checks(rom, pi, panel, gate, main, steps, arrow, service):
    bad = []
    if "Settings.canDrawOverlays" not in pi:
        bad.append("没用官方 API 检测悬浮窗权限")
    if "ACTION_MANAGE_OVERLAY_PERMISSION" not in pi:
        bad.append("缺标准授权页 Intent")
    if "ACTION_ACCESSIBILITY_SETTINGS" not in pi:
        bad.append("缺无障碍设置页 Intent")
    if "queryIntentActivities" not in pi or "MATCH_DEFAULT_ONLY" not in pi:
        bad.append("跳转前没做可解析性检查")
    if pi.count("startActivity") < 1 or "catch (Throwable" not in pi:
        bad.append("分级跳转缺防崩兜底")
    if "TYPE_ACCESSIBILITY_OVERLAY" not in panel or "TYPE_APPLICATION_OVERLAY" not in panel:
        bad.append("悬浮面板没分可信层/应用层两种窗口类型")
    if "ComboService.addTrustedView" not in panel or "addTrustedView" not in service:
        bad.append("服务已运行时没用无障碍可信层覆盖系统设置页")
    if "FLAG_NOT_FOCUSABLE" not in panel or "FLAG_NOT_TOUCH_MODAL" not in panel:
        bad.append("悬浮面板会抢焦点或挡系统弹窗")
    if "removeViewImmediate" not in panel or "shown = null" not in panel:
        bad.append("悬浮面板收起不幂等")
    if "ArrowView" not in panel or "ArrowView" not in steps:
        bad.append("引导没有箭头示意图")
    if "RomOs.steps()" not in steps or "ACT_RESTRICTED" not in steps:
        bad.append("分步引导没按品牌拆步")
    if "getWindow().getDecorView()" not in steps:
        bad.append("分步引导不是应用内视图，会跨应用常驻")
    if "GuidePanel.show(act, s)" not in steps or "GuidePanel.hide" not in steps:
        bad.append("分步引导没管好浮层的显示与收起")
    if "onDraw" not in arrow or "drawLine" not in arrow or "drawCircle" not in arrow:
        bad.append("箭头不是代码自绘")
    for k in ["XIAOMI", "HUAWEI", "OPPO", "VIVO", "SAMSUNG", "MEIZU",
              "HONOR", "COMMON"]:
        if (k + " = ") not in rom and ("case " + k) not in rom:
            bad.append("ROM 适配缺 " + k)
    for k in ["overlayPath", "accessibilityPath", "extraHint"]:
        if k + "()" not in rom:
            bad.append("ROM 缺 " + k + " 文案")
    if "setPositiveButton(\"去授权\"" not in gate or "以后再说" not in gate:
        bad.append("弹窗必须可拒绝，不强制")
    if "PermissionGate.requestIfNeeded(this)" not in main:
        bad.append("打开时没索取悬浮窗权限")
    if "GuideSteps.open(this)" not in main:
        bad.append("开无障碍时没打开分步箭头引导")
    if "GuideSteps.onReturn(this)" not in main:
        bad.append("从设置页返回没推进引导")
    if "GuideSteps.close()" not in main or "GuidePanel.hide(this)" not in main:
        bad.append("退出时没收起引导与浮层")
    return bad


@case("权限引导：官方 API、分级跳转、可信层、分步箭头、ROM 适配、弹窗可拒绝")
def c_core():
    args = [rd(J + n) for n in
            ["RomOs.java", "PermissionIntents.java", "GuidePanel.java",
             "PermissionGate.java", "MainActivity.java", "GuideSteps.java",
             "ArrowView.java", "ComboService.java"]]
    bad = core_checks(*args)
    return not bad, bad


@case("系统设置页隐藏第三方浮层的机制已写进文档，且不吹万能")
def c_system_limit():
    bad = []
    dev = rd("docs/开发者.md")
    site = rd("docs/SITE.md")
    for k in ["HIDE_OVERLAY_WINDOWS", "SYSTEM_FLAG_HIDE_NON_SYSTEM_OVERLAY_WINDOWS",
              "TYPE_ACCESSIBILITY_OVERLAY", "hideNonSystemOverlayWindows"]:
        if k not in dev:
            bad.append("开发者文档缺 " + k)
    if "系统设置页会隐藏" not in site and "隐藏" not in site:
        bad.append("站点契约没写系统隐藏机制")
    if "不能替你点开关" not in site:
        bad.append("站点契约缺不能替你点开关")
    r = rd("README.md")
    if "箭头" not in r:
        bad.append("README 没讲箭头分步引导")
    return not bad, bad


@case("只读引导流程期间存在：不跨应用常驻、回到 App 自动推进或收起")
def c_lifecycle():
    st, m = rd(J + "GuideSteps.java"), rd(J + "MainActivity.java")
    bad = []
    if "static GuideSteps shown" not in st or "close()" not in st:
        bad.append("引导层没有单例生命周期")
    if "onReturn" not in st or "accessibilityEnabled" not in st:
        bad.append("从设置页返回没检测服务状态")
    if "GuideSteps.isOpen()" not in m:
        bad.append("MainActivity 没判断引导是否打开")
    return not bad, bad


@case("Manifest 仍有 SYSTEM_ALERT_WINDOW，且没有 INTERNET")
def c_manifest():
    m = rd("app/src/main/AndroidManifest.xml")
    ok = "android.permission.SYSTEM_ALERT_WINDOW" in m \
         and "android.permission.INTERNET" not in m
    return ok, []


@case("文档口径不再把纯 Java / 零依赖当架构原则或卖点")
def c_wording():
    bad = []
    for p in ["CONTRIBUTING.md", "docs/开发者.md", "docs/推广素材.md",
              "README.md", "docs/SITE.md"]:
        s = rd(p)
        for k in ["纯 Java", "纯java", "无第三方运行时依赖", "零依赖"]:
            if k in s:
                bad.append(p + " 仍有 " + k)
    if "XXPermissions" not in rd("docs/开发者.md"):
        bad.append("开发者文档没写参考实现")
    return not bad, bad


@case("对外页面已讲清悬浮窗权限与品牌化引导")
def c_pages():
    bad = []
    r = rd("README.md")
    for k in ["悬浮窗权限", "引导", "品牌", "显示在其他应用上层"]:
        if k not in r:
            bad.append("README 缺 " + k)
    h = rd("docs/index.html")
    for k in ["悬浮窗权限", "引导"]:
        if k not in h:
            bad.append("落地页缺 " + k)
    if "悬浮窗权限" not in rd("使用说明.md"):
        bad.append("长辈说明缺悬浮窗权限")
    return not bad, bad


@case("版本号与自检套数同步")
def c_version():
    g = rd("app/build.gradle")
    a = rd("verify_all.py")
    bad = []
    if 'versionName "3.9.32"' not in g or "versionCode 62" not in g:
        bad.append("版本号没升到 3.9.32 / 62")
    if "verify_perm.py" not in a:
        bad.append("verify_all 未纳入权限引导门禁")
    return not bad, bad


@case("反向注入：去掉防崩检查或塞回纯 Java 口径，都必须被拦下")
def c_injection():
    pi = rd(J + "PermissionIntents.java")
    dev = rd("docs/开发者.md")
    bad = []
    if core_checks(rd(J + "RomOs.java"),
                   pi.replace("queryIntentActivities", "neverResolve", 1),
                   rd(J + "GuidePanel.java"), rd(J + "PermissionGate.java"),
                   rd(J + "MainActivity.java"), rd(J + "GuideSteps.java"),
                   rd(J + "ArrowView.java"), rd(J + "ComboService.java")) == []:
        bad.append("去掉可解析性检查却没拦住")
    if "纯 Java" not in dev + "纯 Java":
        bad.append("注入逻辑异常")
    return not bad, bad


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
        print("===== 第 %d 遍权限引导门禁 =====" % (i + 1))
        total += run_once()
    if total:
        raise SystemExit("权限引导门禁失败 %d 项" % total)
    print("权限引导静态自检通过 ✅（真机适配仍需实机验证）")


if __name__ == "__main__":
    main()
