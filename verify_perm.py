#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""权限引导门禁（3.9.33 反负优化版）：点一下直达，不许再造中间层。

3.9.31 用悬浮窗权限引导开无障碍、3.9.32 用无障碍权限引导开无障碍，
两次都是循环论证，已整体回滚。这里把「不许复活」写成断言。
两遍全绿才算过；含反向注入自测。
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


def exists(p):
    return os.path.exists(os.path.join(ROOT, p))


J = "app/src/main/java/com/floating/combo/"
DEAD = ["GuidePanel.java", "GuideSteps.java", "ArrowView.java",
        "PermissionGate.java"]


def checks(main, pi, rom, serv, dev):
    bad = []
    for f in DEAD:
        if exists(J + f):
            bad.append("负优化类仍在：" + f)
    for k in ["GuideSteps", "GuidePanel", "PermissionGate", "ArrowView"]:
        if k in main:
            bad.append("MainActivity 仍引用 " + k)
    if "PermissionIntents.gotoAccessibility(this)" not in main:
        bad.append("点无障碍不是直达系统页")
    if "addTrustedView" in serv or "removeTrustedView" in serv:
        bad.append("服务里还有为引导开的可信层通道")
    for k in ["gotoRestrictedSettings", "gotoBrandPermissionPage",
              "canDrawOverlays", "overlayIntents", "accessibilityEnabled"]:
        if k in pi:
            bad.append("PermissionIntents 还留着引导期方法 " + k)
    if "ACTION_ACCESSIBILITY_SETTINGS" not in pi:
        bad.append("缺无障碍设置页 Intent")
    if "queryIntentActivities" not in pi or "MATCH_DEFAULT_ONLY" not in pi:
        bad.append("跳转前没做可解析性检查")
    if "catch (Throwable" not in pi:
        bad.append("分级跳转缺防崩兜底")
    for k in ["overlayPath", "accessibilityPath", "extraHint", "which()"]:
        if k not in rom:
            bad.append("RomOs 缺 " + k)
    if "Step" in rom or "ARROW_" in rom or "steps()" in rom:
        bad.append("RomOs 还留着分步引导结构")
    for k in ["点一下直达", "循环", "负优化", "HIDE_OVERLAY_WINDOWS"]:
        if k not in dev:
            bad.append("开发者文档没写清 " + k)
    return bad


@case("负优化已回滚：四个引导类删净、MainActivity 直达、无可信层通道")
def c_core():
    args = [rd(J + n) for n in ["MainActivity.java", "PermissionIntents.java",
                                "RomOs.java", "ComboService.java"]]
    args.append(rd("docs/开发者.md"))
    bad = checks(*args)
    return not bad, bad


@case("不再索取悬浮窗权限；Manifest 仍无 INTERNET")
def c_perm():
    bad = []
    m = rd("app/src/main/AndroidManifest.xml")
    if "android.permission.INTERNET" in m:
        bad.append("Manifest 竟有 INTERNET 权限")
    gate = rd(J + "PermissionGate.java") if exists(J + "PermissionGate.java") else ""
    if "setPositiveButton" in gate:
        bad.append("还在弹窗索取悬浮窗权限")
    if exists("docs/preview/ui_3931_guide_panels.png") \
            or exists("docs/preview/ui_3932_guide_steps.png"):
        bad.append("负优化预览图没删")
    return not bad, bad


@case("对外页面口径：点一下直达，不承诺设置页浮层，不再用无障碍引导开无障碍")
def c_pages():
    bad = []
    for p in ["README.md", "docs/index.html", "使用说明.md"]:
        s = rd(p)
        for k in ["分步引导", "带箭头", "可信层", "引导面板"]:
            if k in s:
                bad.append(p + " 仍写 " + k)
    r = rd("README.md")
    if "点一下" not in r and "点「无障碍权限」" not in r:
        bad.append("README 没写点一下直达")
    site = rd("docs/SITE.md")
    if "循环" not in site or "负优化" not in site:
        bad.append("站点契约没写这次的教训")
    return not bad, bad


@case("文档口径不再把语言选型或依赖数量写成架构原则或卖点")
def c_wording():
    bad = []
    for p in ["CONTRIBUTING.md", "docs/开发者.md", "docs/推广素材.md",
              "README.md", "docs/SITE.md"]:
        s = rd(p)
        for k in ["纯 Java", "纯java", "无第三方运行时依赖", "零依赖"]:
            if k in s:
                bad.append(p + " 仍有 " + k)
    return not bad, bad


@case("版本号与自检套数同步")
def c_version():
    g = rd("app/build.gradle")
    a = rd("verify_all.py")
    bad = []
    if 'versionName "3.9.33"' not in g or "versionCode 63" not in g:
        bad.append("版本号没升到 3.9.33 / 63")
    if "verify_perm.py" not in a:
        bad.append("verify_all 未纳入权限门禁")
    return not bad, bad


@case("反向注入：把 GuideSteps.open 塞回去必须被拦下")
def c_injection():
    m = rd(J + "MainActivity.java")
    bad = []
    args = [m.replace("    private void openAccSettings() {",
                      "    private void openAccSettings() {\n        GuideSteps.open(this);", 1),
            rd(J + "PermissionIntents.java"), rd(J + "RomOs.java"),
            rd(J + "ComboService.java"), rd("docs/开发者.md")]
    if checks(*args) == []:
        bad.append("塞回中间引导层却没拦住")
    pi = rd(J + "PermissionIntents.java")
    args[0] = m
    args[1] = pi.replace("queryIntentActivities", "neverResolve", 1)
    if checks(*args) == []:
        bad.append("去掉可解析性检查却没拦住")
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
        print("===== 第 %d 遍权限门禁 =====" % (i + 1))
        total += run_once()
    if total:
        raise SystemExit("权限门禁失败 %d 项" % total)
    print("权限门禁通过 ✅（真机开启仍只能本人确认）")


if __name__ == "__main__":
    main()
