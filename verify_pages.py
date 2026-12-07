#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对外页面门禁：GitHub / Pages / 文档必须跟当前软件版本一致。

发新版只改 app/build.gradle 的版本号，这里就会点名哪一页没跟上，
避免「软件一直更新、GitHub 页面原地踏步」。

只校验文本口径，不联网；仓库 description 由 docs/repo-meta.json 声明、
推送脚本同步到 GitHub API。
"""
import io
import json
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


def ver():
    g = rd("app/build.gradle")
    m = re.search(r'versionName\s+"([^"]+)"', g)
    c = re.search(r"versionCode\s+(\d+)", g)
    return (m.group(1) if m else ""), (c.group(1) if c else "")


VERSION, CODE = ver()

# 每个对外页面必须出现的现状口径（按文件挑最小必要集合）
REQUIRED = {
    "README.md": ["两个独立的小球", VERSION, "kandeqing-v", "feed.atom",
                  "诊断", "复制朗读", "AOCI", "明朗"],
    "README.en.md": ["Two independent floating balls", VERSION, "kandeqing-v",
                     "feed.atom", "Diagnostics", "Copy & Read", "AOCI"],
    "docs/index.html": ["两个独立小球", VERSION, "ball-before-after-323.png",
                        "switch-track-before-after.png", "椭圆底",
                        "ui_3929_all.png", "ui_3929_before_after.png",
                        "ui_3929_themes.png", "ui_3929_fab.png",
                        "ui_3929_sheet.png", "ui_3929_sheet_drag.png",
                        "ui_3929_zoom_before_after.png",
                        "ui_3929_tidy_before_after.png",
                        "实时预览", "底部弹层", "Wrap", "语速",
                        "独立浮起", "悬浮胶囊导航", "红绿球",
                        "feed.atom", "诊断与日志", "AOCI", "kandeqing-latest.apk"],
    "使用说明.md": ["两个小球", "绿球", "feed.atom", "诊断与日志"],
    "docs/开发者.md": ["VERSION_MARK", "verify_pages.py", "AOCI", "ClipReader.java"],
    "docs/推广素材.md": ["两个独立小球", "Two independent floating balls", VERSION],
    "promo/下载页.html": ["绿喇叭球", "kandeqing-latest.apk"],
    "docs/privacy.md": ["剪贴板", "验证码", "诊断日志"],
    "SECURITY.md": ["kandeqing-v<版本>.apk", VERSION, "feed.atom", "固定签名"],
    "CONTRIBUTING.md": ["aoci_sync.py", "verify_pages.py", "绿球"],
    ".github/ISSUE_TEMPLATE/bug_report.md": ["绿球", "自动朗读"],
    ".github/PULL_REQUEST_TEMPLATE.md": ["verify_pages", "aoci_sync.py"],
    "app/src/main/res/values/strings.xml": ["两个独立悬浮球", "绿喇叭球"],
    "docs/aoci.md": ["aoci.txt", "baseline.json", "不进 APK"],
    "docs/repo-meta.json": ["VERSION_MARK", "两个独立悬浮球"],
    "docs/design.md": ["Vite", "shadcn/ui", "Excalidraw", "零外部依赖",
                       "信息架构", "可访问性"],
    "docs/app-ui.md": ["FluxDown", "render_ui.py", "iconTile", "业务电路",
                       "pageTitle", "悬浮胶囊", "红绿球", "底部弹层", "无障碍权限"],
}

# 精确禁止的过时口径（只在「历史/否定」语境外用）
BANNED = [
    "一个悬浮球，把「按住放大」",       # README 旧首屏
    "One floating ball that does both",  # 英文 README 旧首屏
    "One ball. Two actions.",           # 落地页旧英文段
    "只有两个动作",                      # 落地页旧 how 标题
    "最终选「清釉」",                    # 3.9.21 过时预览节
    "3.9.21 · 配色与层级",               # 落地页旧预览节标题
    "kanqing-<版本>.apk",                # SECURITY 旧资产名
    "skip password fields",              # 英文 README 与代码相反
    "屏幕右边就会出现一个小球",          # 给长辈说明旧文案
    "屏幕上有个小球",                    # 推广短帖旧文案
    "收进了一个悬浮球里",                # 推广长帖旧文案
    "The ball appears at the screen edge",  # 英文 README 旧安装步骤
    "3. 屏幕边上出现小球",               # 中文 README 旧安装步骤
]

SCAN = ["README.md", "README.en.md", "docs/index.html", "使用说明.md",
        "docs/推广素材.md", "promo/下载页.html", "SECURITY.md",
        "CONTRIBUTING.md"]


@case("版本号能从 build.gradle 读到，且所有页面写的是当前版本")
def c_version():
    if not VERSION or not CODE:
        return False, "读不到 versionName / versionCode"
    bad = []
    for p in ["README.md", "README.en.md", "docs/index.html", "SECURITY.md"]:
        s = rd(p)
        if VERSION not in s:
            bad.append(p)
    return not bad, bad


@case("每个对外页面都带齐当前现状关键词")
def c_required():
    bad = []
    for p, keys in REQUIRED.items():
        if not os.path.exists(os.path.join(ROOT, p)):
            bad.append(p + "(缺文件)")
            continue
        s = rd(p)
        want = [VERSION if k == "VERSION_MARK" else k for k in keys]
        miss = [k for k in want if k not in s]
        if miss:
            bad.append("%s 缺 %s" % (p, miss))
    return not bad, bad


@case("页面上不残留任何过期版本标记（徽章 / 当前版本 / versionCode / 直链）")
def c_stale_version():
    pats = [
        r"badge/version-(3\.9\.\d+)",
        r"当前版本\s*(?:<b>)?(3\.9\.\d+)",
        r"versionCode\s*(\d+)",
        r"verified\s+(3\.9\.\d+)",
        r"实测已是\s*(3\.9\.\d+)",
        r"kandeqing-v(3\.9\.\d+)\.apk",
    ]
    scan = ["README.md", "README.en.md", "docs/index.html", "使用说明.md",
            "docs/开发者.md", "docs/推广素材.md", "promo/下载页.html", "SECURITY.md"]
    bad = []
    for p in scan:
        t = rd(p)
        for pat in pats:
            expect = CODE if "versionCode" in pat else VERSION
            for m in re.finditer(pat, t):
                v = m.group(1)
                if v != expect:
                    bad.append("%s -> %s (应为 %s)" % (p, v, expect))
    return not bad, bad


@case("页面上没有残留过时口径")
def c_banned():
    bad = []
    for p in SCAN:
        s = rd(p)
        for b in BANNED:
            if b in s:
                bad.append("%s -> %r" % (p, b))
    return not bad, bad


@case("落地页所有主 CTA 都是 raw 无缓存直链，不是会滞后一版的 jsDelivr")
def c_landing_btn():
    h = rd("docs/index.html")
    want = "https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk"
    hrefs = re.findall(r'<a class="btn btn-p" href="([^"]+)"', h)
    if not hrefs:
        return False, "找不到主下载按钮"
    bad = [u for u in hrefs if u != want]
    return not bad, bad or ("%d 个主 CTA 全部一致" % len(hrefs))


@case("落地页设计基线：零外部依赖 / 可访问性 / 产品可视化 / 技术细节折叠")
def c_design_rules():
    h = rd("docs/index.html")
    forbidden = ["<script", "fonts.googleapis", "cdn.tailwindcss",
                 '<link rel="stylesheet"', "@import url("]
    needed = {
        "零外部依赖": not any(x in h for x in forbidden),
        "跳过导航": 'class="skip"' in h and 'href="#main"' in h,
        "焦点可见": ":focus-visible" in h,
        "减少动效": "prefers-reduced-motion" in h,
        "高对比偏好": "prefers-contrast" in h,
        "深色跟随": "prefers-color-scheme" in h,
        "语义化地标": all(t in h for t in ["<header", "<nav", "<main", "<footer"]),
        "SVG 有替代文本": 'role="img"' in h and "aria-label" in h,
        "图片懒加载与 alt": 'loading="lazy"' in h and "alt=" in h,
        "Hero 产品示意": '<svg class="phone"' in h and 'class="legend"' in h,
        "数字弹药库": "proof-grid" in h,
        "技术细节折叠": "<details" in h and "<summary" in h,
        "表格可滚动与语义": "table-wrap" in h and 'scope="col"' in h,
        "收尾重复主 CTA": 'class="final"' in h,
    }
    bad = [k for k, v in needed.items() if not v]
    return not bad, bad


@case("数字弹药库是活数据，跟仓库实际一致（不写死会过期的数字）")
def c_live_numbers():
    h = rd("docs/index.html")
    bad = []
    n_files = len(json.loads(rd(".aoci/baseline.json"))["files"])
    m = re.search(r"<b>(\d+)</b><span>个受管文件", h)
    if not m or int(m.group(1)) != n_files:
        bad.append("受管文件数应为 %d" % n_files)
    feed_path = os.path.join(ROOT, "docs", "feed.atom")
    if os.path.exists(feed_path):
        n_rel = io.open(feed_path, encoding="utf-8").read().count("<entry>")
        if n_rel < 30:
            bad.append("订阅源条目数异常：%d" % n_rel)
        if "逐版留档" not in h:
            bad.append("数字条应写逐版留档，不写死会随发版过期的具体数字")
    n_suites = len(re.findall(r'"(verify_[a-z_]+\.py)"', rd("verify_all.py")))
    m = re.search(r"<b>(\d+)</b><span>套自检", h)
    if not m or int(m.group(1)) != n_suites:
        bad.append("自检套数应为 %d" % n_suites)
    if "android.permission.INTERNET" in rd("app/src/main/AndroidManifest.xml"):
        bad.append("Manifest 出现 INTERNET，零联网承诺失效")
    m = re.search(r"<b>(\d+)</b><span>项联网权限", h)
    if not m or m.group(1) != "0":
        bad.append("联网权限数应为 0")
    if "MIT" not in rd("LICENSE"):
        bad.append("LICENSE 不是 MIT")
    return not bad, bad


@case("落地页结构完整：footer 在最后，无页脚后悬挂 section，无过时预览")
def c_landing_order():
    h = rd("docs/index.html")
    i_footer = h.find("<footer")
    i_body_end = h.find("</body>")
    i_last_sec = h.rfind("<section")
    checks = {
        "footer 存在": i_footer > 0,
        "section 全在 footer 之前": i_last_sec < i_footer,
        "footer 在 body 结束前": i_footer < i_body_end,
        "无 3.9.21 旧预览节": "3.9.21 · 配色与层级" not in h,
        "无 palette-before 旧图": "preview/palette-before.png" not in h,
        "有球色定稿预览": "preview/ball-before-after-323.png" in h,
        "有开关改前改后预览": "preview/switch-track-before-after.png" in h,
        "有 App UI 四页预览": "preview/ui_3929_all.png" in h,
        "有 App UI 改前改后对照": "preview/ui_3929_before_after.png" in h,
        "有 App UI 浅深主题对照": "preview/ui_3929_themes.png" in h,
        "有独立 FAB 两态说明图": "preview/ui_3929_fab.png" in h,
        "有底部弹层说明图": "preview/ui_3929_sheet.png" in h,
        "有下拉收起过程图": "preview/ui_3929_sheet_drag.png" in h,
        "nav 有订阅入口": 'href="#subscribe"' in h,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, bad


@case("订阅源与固定直链在关键页面口径一致")
def c_links():
    feed = "https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom"
    raw = "https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk"
    bad = []
    for p in ["README.md", "README.en.md", "docs/index.html", "使用说明.md", "SECURITY.md"]:
        s = rd(p)
        if feed not in s:
            bad.append(p + " 缺 feed.atom")
    for p in ["README.md", "README.en.md", "docs/index.html", "使用说明.md",
              "promo/下载页.html", "SECURITY.md"]:
        if raw not in rd(p):
            bad.append(p + " 缺 raw 直链")
    return not bad, bad


@case("仓库简介声明文件齐全，且与页面口径一致")
def c_meta():
    p = "docs/repo-meta.json"
    if not os.path.exists(os.path.join(ROOT, p)):
        return False, "缺 docs/repo-meta.json"
    m = json.loads(rd(p))
    d = m.get("description", "")
    t = m.get("topics", [])
    ok = ("两个独立悬浮球" in d and "clipboard" in d.lower()
          and "no internet" in d.lower()
          and "Two independent floating balls" in d
          and len(t) >= 15 and "clipboard" in " ".join(t)
          and "aoci" in " ".join(t))
    return ok, {"description_len": len(d), "topics": len(t)}


@case("verify_all 已纳入页面门禁与 AOCI 门禁")
def c_gate():
    s = rd("verify_all.py")
    return ("verify_pages.py" in s and "verify_aoci.py" in s), ""


@case("AOCI 生成器把页面维护写进了 S 字段")
def c_aoci_docs():
    c = rd("aoci.code.txt")
    return ("当前版本文案" in c and "verify_pages.py" in c
            and "kandeqing-v" in c), ""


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
        print("===== 第 %d 遍（版本 %s / versionCode %s）=====" % (i + 1, VERSION, CODE))
        total += run_once()
    if total:
        raise SystemExit("对外页面门禁失败 %d 项：页面没跟上软件现状" % total)
    print("对外页面与当前版本一致 ✅（%s / versionCode %s）" % (VERSION, CODE))


if __name__ == "__main__":
    main()
