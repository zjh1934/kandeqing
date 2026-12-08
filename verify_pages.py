#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对外页面门禁：按 docs/SITE.md 的新基准校验，不沿用任何旧版章节关键词。

页面清单从站点契约里解析 —— 新增对外页面不登记就不会被检查，也就不算交付。
两遍全绿才算过；含反向注入自测，确保门禁不是摆设。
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
RAW = "https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk"
FEED = "https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom"

SKELETON = ["id=\"hero-title\"", "class=\"proof\"", "id=\"start\"", "id=\"what\"",
            "id=\"limits\"", "id=\"trust-h\"", "id=\"download\"", "id=\"docs-h\"",
            "id=\"faq\"", "class=\"final", "<footer"]


def registered_pages():
    s = rd("docs/SITE.md")
    paths = re.findall(r"`([^`]+\.(?:md|html|json|yml|yaml))`", s)
    return sorted(set(p for p in paths if "*" not in p and not p.startswith("http")))


def l1_checks(h):
    """对一份落地页文本跑新契约的硬约束；反向注入也复用它。"""
    bad = []
    pos = [h.find(k) for k in SKELETON]
    if any(p < 0 for p in pos) or pos != sorted(pos):
        bad.append("九段骨架顺序")
    btns = re.findall(r'<a class="btn" href="([^"]+)"', h)
    if not btns or any(u != RAW for u in btns):
        bad.append("唯一主 CTA 必须指向 raw 直链")
    if len(btns) > 3:
        bad.append("主 CTA 过多（同一个 offer 最多三处）")
    for pat in ("<script", "<link ", "<img src=\"http", "@import",
                "url(http", "fonts.googleapis", "cdn.jsdelivr.net/npm"):
        if pat in h:
            bad.append("外部资源: " + pat)
    for pat in ('class="skip"', "prefers-color-scheme", "prefers-reduced-motion",
                "prefers-contrast", "focus-visible", "<main", "scope=\"col\"",
                "<title id=", "<desc id="):
        if pat not in h:
            bad.append("可访问性基线: " + pat)
    if h.find("</footer>") > h.find("</body>") or h.find("<section", h.find("</footer>")) > 0:
        bad.append("footer 之后还有 section")
    if "releases.atom" in h and "不能填 Release 网页" not in h:
        bad.append("不得把 releases.atom 当下载源")
    if FEED not in h or RAW not in h:
        bad.append("订阅与直链必须同时说清")
    return bad


@case("站点契约登记的每个对外页面都真实存在")
def c_registered():
    bad = [p for p in registered_pages() if not os.path.exists(os.path.join(ROOT, p))]
    return not bad, bad


@case("关键页面清单齐全，新页面不登记就不算交付")
def c_required():
    need = ["README.md", "README.en.md", "docs/index.html", "docs/SITE.md",
            "使用说明.md", "docs/privacy.md", "SECURITY.md", "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md", "docs/开发者.md", "docs/aoci.md", "docs/design.md",
            "docs/app-ui.md", "docs/推广素材.md", "docs/repo-meta.json",
            "promo/下载页.html", ".github/ISSUE_TEMPLATE/bug_report.md",
            ".github/ISSUE_TEMPLATE/feature_request.md",
            ".github/ISSUE_TEMPLATE/config.yml", ".github/PULL_REQUEST_TEMPLATE.md"]
    reg = set(registered_pages())
    bad = [p for p in need if p not in reg or not os.path.exists(os.path.join(ROOT, p))]
    return not bad, bad


@case("站点契约写明三层受众、九段骨架、单一真源与零外部资源")
def c_contract():
    s = rd("docs/SITE.md")
    need = ["L1", "L2", "L3", "九段", "Identity", "Quickstart", "Boundaries",
            "Download", "单一真源", "零外部资源", "反向注入", "唯一主 CTA"]
    bad = [k for k in need if k not in s]
    return not bad, bad


@case("版本号从 build.gradle 读，页面里不许残留旧版本")
def c_version():
    hist = {"CHANGELOG.md", "AGENTS.md", "aoci.code.txt", "aoci.txt", "aoci.meta.txt"}
    bad = []
    for p in registered_pages():
        if p in hist or not os.path.exists(os.path.join(ROOT, p)):
            continue
        s = rd(p)
        for v in set(re.findall(r"3\.9\.\d+", s)):
            if v != VERSION:
                bad.append("%s -> %s (应为 %s)" % (p, v, VERSION))
    g = rd("app/build.gradle")
    if 'versionName "%s"' % VERSION not in g or "versionCode %s" % CODE not in g:
        bad.append("build.gradle 版本声明")
    return not bad, bad


@case("落地页按九段骨架、唯一主 CTA、零外部资源、可访问性基线")
def c_landing():
    h = rd("docs/index.html")
    bad = l1_checks(h)
    return not bad, bad


@case("数字弹药库是活数据：历史版本 / 自检 / 受管文件 / 零联网权限")
def c_live_numbers():
    h = rd("docs/index.html")
    bad = []
    feed = rd("docs/feed.atom")
    n_feed = feed.count("<entry>")
    m = re.search(r'<b id="n-versions">(\d+)</b>', h)
    if not m or int(m.group(1)) not in (n_feed, n_feed + 1):
        bad.append("历史版本数应为 %d（发版窗口允许 +1）" % n_feed)
    va = rd("verify_all.py")
    suites = re.search(r"SUITES\s*=\s*\[(.*?)\]", va, re.S)
    n_suites = len(re.findall(r'"verify_\w+\.py"', suites.group(1))) if suites else 0
    m = re.search(r'<b id="n-checks">(\d+)</b>', h)
    if not m or int(m.group(1)) != n_suites:
        bad.append("自检套数应为 %d" % n_suites)
    n_files = len(json.loads(rd(".aoci/baseline.json"))["files"])
    m = re.search(r'<b id="n-managed">(\d+)</b>', h)
    if not m or int(m.group(1)) != n_files:
        bad.append("受管文件数应为 %d" % n_files)
    if "<b>0</b><span>个联网权限" not in h:
        bad.append("零联网权限数字")
    if "INTERNET" in rd("app/src/main/AndroidManifest.xml"):
        bad.append("Manifest 竟有 INTERNET 权限")
    return not bad, bad


@case("订阅源每条只有一个 APK 附件，不指向网页、不带重复链接")
def c_feed():
    a = rd("docs/feed.atom")
    j = json.loads(rd("docs/feed.json"))
    bad = []
    if a.count("<entry>") < 2:
        bad.append("订阅源被覆盖成单条目")
    if a.count("<link") != a.count("<entry>") + 1:
        bad.append("每条 link 数不等于 1（+1 个 self）")
    if 'rel="alternate"' in a or "text/html" in a or "/releases/tag/" in a:
        bad.append("订阅源含网页链接")
    for c in re.findall(r'<content type="text">(.*?)</content>', a, re.S):
        if "http" in c:
            bad.append("content 里放了第二个 URL")
            break
    if "home_page_url" in j:
        bad.append("JSON Feed 带首页 URL")
    for it in j["items"]:
        if "url" in it or "external_url" in it or len(it.get("attachments", [])) != 1:
            bad.append("JSON Feed 条目 %s 附件不唯一" % it.get("id"))
            break
    return not bad, bad


@case("L1 页面口径统一：双球 / 零网络权限 / 诚实边界 / 直链")
def c_voice():
    checks = {
        "README.md": ["两个独立悬浮球", "零网络权限", "读不到图片里的字", RAW],
        "README.en.md": ["Two independent floating balls", "no INTERNET permission",
                         "No text inside images", RAW],
        "docs/index.html": ["两个独立悬浮球", "零网络权限", "读不到图片里的字", RAW, FEED],
        "promo/下载页.html": ["两个小球", "不联网", RAW, FEED],
        "使用说明.md": ["两个小球", "不存、不记、不上传", RAW],
    }
    bad = []
    for p, keys in checks.items():
        s = rd(p)
        for k in keys:
            if k not in s:
                bad.append("%s 缺 %s" % (p, k))
    return not bad, bad


@case("README 是落地页不是文档：短、无旧章节、技术细节下沉")
def c_readme():
    bad = []
    for p, cap in [("README.md", 200), ("README.en.md", 200)]:
        s = rd(p)
        n = len(s.splitlines())
        if n > cap:
            bad.append("%s %d 行 > %d" % (p, n, cap))
        for old in ["30 秒看懂", "为什么 GitHub 上找不到第二个", "三个真实场景",
                    "看得见的改动", "版本流水账"]:
            if old in s:
                bad.append("%s 复活旧章节 %s" % (p, old))
        if "docs/SITE.md" not in s and "Site contract" not in s:
            bad.append("%s 没指向站点契约" % p)
    return not bad, bad


@case("推广素材不写死版本号，避免发版后过期")
def c_promo():
    s = rd("docs/推广素材.md")
    bad = ["写死了 %s" % v for v in set(re.findall(r"3\.9\.\d+", s))]
    return not bad, bad


@case("反向注入：把主 CTA 改成 Release 网页 / 打乱骨架，门禁必须拦下")
def c_injection():
    h = rd("docs/index.html")
    bad = []
    broken = h.replace('href="%s"' % RAW,
                       'href="https://github.com/zjh1934/kandeqing/releases/latest"', 1)
    if not any("主 CTA" in x for x in l1_checks(broken)):
        bad.append("主 CTA 被换成网页却没拦住")
    shuffled = h.replace('id="limits"', 'id="limits-x"', 1)
    if not l1_checks(shuffled):
        bad.append("骨架缺一段却没拦住")
    if "外部资源: <script" not in l1_checks(h + "<script src=\"http://x\"></script>"):
        bad.append("插入外部脚本却没拦住")
    return not bad, bad


@case("设计文档与渲染器都指向站点契约，预览图确实产出")
def c_previews():
    bad = []
    if "站点契约" not in rd("docs/design.md") or "SITE.md" not in rd("docs/app-ui.md"):
        bad.append("设计文档没指向契约")
    r = rd("tools/render_site.py")
    if "css_colors" not in r or "site_before_after" not in r:
        bad.append("渲染器没从 HTML 读色值 / 没画对照图")
    for f in ["site_desktop.png", "site_dark.png", "site_mobile.png",
              "site_before_after.png"]:
        if not os.path.exists(os.path.join(ROOT, "docs", "preview", f)):
            bad.append("缺预览 " + f)
    return not bad, bad


@case("verify_all 已纳入页面门禁与 AOCI 门禁")
def c_gate():
    s = rd("verify_all.py")
    return ("verify_pages.py" in s and "verify_aoci.py" in s), ""


@case("AOCI 认知卷写进了站点契约这条红线")
def c_aoci_docs():
    c = rd("aoci.code.txt")
    return ("docs/SITE.md" in c and "verify_pages.py" in c
            and "render_site.py" in c), ""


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
        raise SystemExit("对外页面门禁失败 %d 项" % total)
    print("对外页面符合站点契约 ✅（%s / versionCode %s）" % (VERSION, CODE))


if __name__ == "__main__":
    main()
