#!/usr/bin/env python3
"""Code-drawn previews of the public site. Not browser screenshots.

Colours are parsed back from docs/index.html :root so the preview and the real
page cannot drift. Output: docs/preview/site_*.png
"""
import io, os, re, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "preview")
HTML = os.path.join(ROOT, "docs", "index.html")


FONT = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
_CACHE = {}


def font(sz, bold=False):
    key = (sz, bold)
    if key not in _CACHE:
        path = FONT_BOLD if bold else FONT
        try:
            _CACHE[key] = ImageFont.truetype(path, sz)
        except Exception:
            _CACHE[key] = ImageFont.truetype(FONT, sz)
    return _CACHE[key]


def css_colors(dark=False):
    s = io.open(HTML, encoding="utf-8").read()
    block = re.search(r":root\{(.*?)\}", s, re.S)
    vals = dict(re.findall(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})", block.group(1)))
    if dark:
        d = re.search(r"@media \(prefers-color-scheme:dark\)\{\s*:root\{(.*?)\}", s, re.S)
        vals.update(dict(re.findall(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})", d.group(1))))
    return vals


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Page:
    def __init__(self, w, h, dark=False, scale=1):
        self.w, self.h, self.scale = w, h, scale
        c = css_colors(dark)
        self.dark = dark
        self.BG = rgb(c["bg"]); self.CARD = rgb(c["surface"])
        self.INK = rgb(c["ink"]); self.INK2 = rgb(c["ink-2"])
        self.INK3 = rgb(c["ink-3"]); self.LINE = rgb(c["line"])
        self.ACC = rgb(c["accent"]); self.ACC_SOFT = rgb(c["accent-soft"])
        self.ON_ACC = rgb(c["on-accent"]); self.OK = rgb(c["ok"])
        self.im = Image.new("RGB", (w, h), self.BG)
        self.d = ImageDraw.Draw(self.im)

    def F(self, sz, bold=False):
        return font(int(sz * self.scale), bold)

    def t(self, x, y, txt, sz, color, bold=False, anchor="la"):
        self.d.text((int(x * self.scale), int(y * self.scale)), txt,
                    font=self.F(sz, bold), fill=color, anchor=anchor)

    def rect(self, x, y, w, h, fill, radius=0, outline=None, width=1):
        x, y, w, h = [int(v * self.scale) for v in (x, y, w, h)]
        o = rgb(outline) if isinstance(outline, str) else outline
        f = rgb(fill) if isinstance(fill, str) else fill
        if radius:
            self.d.rounded_rectangle((x, y, x + w, y + h), radius=int(radius * self.scale),
                                     fill=f, outline=o, width=int(width * self.scale))
        else:
            self.d.rectangle((x, y, x + w, y + h), fill=f, outline=o,
                             width=int(width * self.scale))

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        cx, cy, r = int(cx * self.scale), int(cy * self.scale), int(r * self.scale)
        o = rgb(outline) if isinstance(outline, str) else outline
        f = rgb(fill) if isinstance(fill, str) else fill
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=f, outline=o,
                       width=int(width * self.scale))

    def line(self, x1, y1, x2, y2, color, width=1):
        self.d.line([int(v * self.scale) for v in (x1, y1, x2, y2)],
                    fill=color, width=int(width * self.scale))

    def btn(self, x, y, w, label):
        self.rect(x, y, w, 56, self.ACC, radius=14)
        self.t(x + w / 2, y + 28, label, 17, self.ON_ACC, True, anchor="mm")

    def nav(self, w, compact=False):
        self.line(0, 64, w, 64, self.LINE)
        self.t(24, 32, "看得清", 20, self.INK, True, anchor="lm")
        self.t(112, 32, "KANDEQING", 12, self.INK3, anchor="lm")
        if compact:
            self.t(w - 24, 32, "GitHub", 14, self.INK2, anchor="rm")
        else:
            for i, lab in enumerate(["三步上手", "能做什么", "先说边界", "下载", "GitHub"]):
                self.t(w - 560 + i * 108, 32, lab, 14, self.INK2, anchor="lm")

    def art(self, cx, cy, s=1.0):
        """Inline-SVG equivalent: phone + magnifier + two balls."""
        pw, ph = 214 * s, 354 * s
        x, y = cx - pw / 2, cy - ph / 2
        self.rect(x, y, pw, ph, "#FFFFFF" if not self.dark else "#161C26",
                  radius=32 * s, outline="#D8E0EE" if not self.dark else "#28313F", width=2)
        self.rect(cx - 36 * s, y + 10 * s, 72 * s, 10 * s,
                  "#12161C" if not self.dark else "#F2F5FA", radius=5 * s)
        self.rect(x + 16 * s, y + 46 * s, pw - 32 * s, 110 * s,
                  "#F7F9FC" if not self.dark else "#0E1218", radius=12 * s)
        self.t(x + 30 * s, y + 58 * s, "用药说明", 12 * s, self.INK3)
        self.t(x + 30 * s, y + 78 * s, "一次 1 片，一日 3 次", 14 * s, self.INK, True)
        for i, ww in enumerate([pw - 32 * s, pw - 60 * s, pw - 44 * s]):
            self.rect(x + 16 * s, y + 178 * s + i * 20 * s, ww, 8 * s,
                      self.LINE, radius=4 * s)
        gx, gy, gr = cx - 20 * s, cy - 6 * s, 68 * s
        self.circle(gx, gy, gr, "#EAF0FF" if not self.dark else "#1D2A47",
                    outline=self.ACC, width=3)
        self.t(gx - gr * .72, gy - 8 * s, "一次 1 片", 20 * s, self.INK, True)
        self.circle(gx + gr * .88, gy + gr * .72, 14 * s, "#FFFFFF", outline=self.ACC, width=3)
        self.t(gx + gr * .88, gy + gr * .72, "白", 11 * s, self.ACC, True, anchor="mm")
        gx2, gy2 = cx + 150 * s, cy + 118 * s
        self.circle(gx2, gy2, 24 * s, "#1E8A68")
        self.t(gx2, gy2, "开", 16 * s, "#FFFFFF", True, anchor="mm")
        if s >= .8:
            self.line(cx - 190 * s, cy - 120 * s, x + 10 * s, cy - 80 * s, self.ACC, 2)
            self.t(cx - 190 * s, cy - 138 * s, "按住放大", 13 * s, self.ACC, True)
            self.line(cx - 190 * s, cy + 30 * s, x + 10 * s, cy + 40 * s, self.ACC, 2)
            self.t(cx - 190 * s, cy + 12 * s, "点一下念", 13 * s, self.ACC, True)
            self.line(gx2, gy2 + 26 * s, gx2, gy2 + 40 * s, (30, 138, 104), 2)
            self.t(gx2, gy2 + 44 * s, "复制完点它", 13 * s, "#1E8A68", True, anchor="ma")
        else:
            # 窄屏：三条标注收成示意下方一行，不再压在手机边框上
            self.t(cx, y + ph + 18, "按住放大 · 点一下念 · 复制完点它",
                   12, self.INK3, True, anchor="ma")

    def proof(self, y, w, cols=5):
        gap, pad = 16, 24
        cw = (w - 2 * pad - gap * (cols - 1)) / cols
        vals = [("46", "个历史版本"), ("10", "套自检"), ("0", "个联网权限"),
                ("77", "个受管文件"), ("MIT", "开源许可")]
        for i, (v, lab) in enumerate(vals):
            x = pad + i * (cw + gap)
            self.rect(x, y, cw, 96, self.CARD, radius=20, outline=self.LINE)
            self.t(x + 20, y + 24, v, 28, self.ACC, True)
            self.t(x + 20, y + 62, lab, 12, self.INK3)
        return y + 96

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        p = os.path.join(OUT, name)
        self.im.save(p)
        print(name, os.path.getsize(p), "B")
        return p


def desktop(dark=False, name="site_desktop.png"):
    p = Page(1440, 1000, dark)
    p.nav(1440)
    # facts
    facts = "版本 3.9.29   ·   MIT   ·   Android 7.0+   ·   零网络权限   ·   CI 真编译通过"
    p.t(80, 124, facts, 14, p.INK3)
    p.t(80, 172, "字太小？按住放大。", 56, p.INK, True)
    p.t(80, 244, "不想看？点一下，", 56, p.INK, True)
    p.t(80, 316, "念给你听。", 56, p.ACC, True)
    p.t(80, 408, "给看小字费劲的人做的 Android 辅助工具。", 20, p.INK2)
    p.t(80, 444, "两个独立悬浮球：白球管屏幕上的字，绿球管你刚复制的字。", 20, p.INK2)
    p.t(80, 504, "文字只从官方无障碍树读取，本机交给系统语音引擎。", 16, p.INK2)
    p.t(80, 532, "INTERNET 权限根本没有申请 —— 系统层面没有联网能力。", 16, p.INK2)
    p.btn(80, 580, 248, "下载安装包 · APK")
    p.t(80, 656, "链接永不变 · 订阅全部历史版本 · 看源码", 14, p.INK3)
    p.art(1080, 360, 1.0)
    p.line(0, 720, 1440, 720, p.LINE)
    p.proof(760, 1440)
    return p.save(name)


def mobile(name="site_mobile.png"):
    p = Page(390, 844, False)
    p.nav(390, compact=True)
    p.t(20, 96, "版本 3.9.29 · MIT · Android 7.0+", 12, p.INK3)
    p.t(20, 136, "字太小？", 32, p.INK, True)
    p.t(20, 178, "按住放大。", 32, p.ACC, True)
    p.t(20, 228, "不想看？点一下，", 32, p.INK, True)
    p.t(20, 270, "念给你听。", 32, p.ACC, True)
    p.t(20, 336, "给看小字费劲的人做的 Android 辅助工具。", 16, p.INK2)
    p.t(20, 364, "两个独立悬浮球，放大、念字、读剪贴板。", 16, p.INK2)
    p.btn(20, 408, 350, "下载安装包 · APK")
    p.t(20, 480, "链接永不变 · 订阅历史版本 · 看源码", 12, p.INK3)
    p.art(195, 650, .62)
    return p.save(name)


def before_after(name="site_before_after.png"):
    """3.9.29 old draft vs 3.9.30 rebuilt, side by side."""
    W, H = 1520, 940
    im = Image.new("RGB", (W, H), (246, 248, 251))
    d = ImageDraw.Draw(im)
    T = lambda x, y, s, sz, col, b=False, a="la": d.text((x, y), s, font=font(sz, b), fill=col, anchor=a)

    # ---- left: old draft ----
    d.rectangle((0, 0, 750, H), fill=(28, 32, 40))
    T(40, 40, "重做前（旧稿）", 20, (255, 255, 255), True)
    T(40, 78, "拉垮在哪：首屏看不到产品长什么样", 13, (170, 180, 195))
    d.ellipse((250, 150, 550, 450), outline=(90, 105, 130), width=3)
    d.ellipse((300, 200, 500, 400), outline=(70, 85, 110), width=2)
    T(400, 300, "抽象圆环", 16, (130, 145, 170), False, "mm")
    T(40, 490, "字太小？按住放大。", 34, (235, 240, 248), True)
    T(40, 540, "不想看？点一下，念给你听。", 20, (190, 200, 215))
    for i, lab in enumerate(["订阅源", "直链", "CDN 缓存", "44 条", "AOCI", "版本流水账"]):
        x = 40 + (i % 3) * 150
        y = 610 + (i // 3) * 46
        d.rounded_rectangle((x, y, x + 136, y + 34), radius=8, fill=(44, 50, 62))
        T(x + 68, y + 17, lab, 12, (170, 180, 195), False, "mm")
    d.rounded_rectangle((40, 730, 210, 786), radius=10, fill=(47, 91, 234))
    T(125, 758, "按钮一", 15, (255, 255, 255), True, "mm")
    d.rounded_rectangle((226, 730, 396, 786), radius=10, fill=(47, 91, 234))
    T(311, 758, "按钮二", 15, (255, 255, 255), True, "mm")
    d.rounded_rectangle((412, 730, 582, 786), radius=10, fill=(47, 91, 234))
    T(497, 758, "按钮三", 15, (255, 255, 255), True, "mm")
    T(40, 830, "「3.9.23 → 3.9.29 看得见的改动」占一整节", 12, (150, 160, 180))
    T(40, 856, "4 个 section 挂在 </footer> 后面", 12, (150, 160, 180))

    # ---- right: new ----
    d.rectangle((770, 0, W, H), fill=(247, 249, 252))
    T(810, 40, "重做后（新稿）", 20, (18, 22, 28), True)
    T(810, 78, "九段骨架 · 一个主 CTA · 零外部资源", 13, (107, 118, 134))
    d.line((770, 108, W, 108), fill=(227, 232, 240))
    T(810, 140, "版本 3.9.29 · MIT · Android 7.0+ · 零网络权限", 12, (107, 118, 134))
    T(810, 186, "字太小？按住放大。", 30, (18, 22, 28), True)
    T(810, 228, "不想看？点一下，", 30, (18, 22, 28), True)
    T(810, 270, "念给你听。", 30, (47, 91, 234), True)
    T(810, 326, "给看小字费劲的人做的 Android 辅助工具。", 15, (71, 81, 97))
    T(810, 352, "两个独立悬浮球，各管各的。", 15, (71, 81, 97))
    T(810, 384, "INTERNET 权限根本没有申请。", 14, (71, 81, 97))
    d.rounded_rectangle((810, 416, 1058, 472), radius=14, fill=(47, 91, 234))
    T(934, 444, "下载安装包 · APK", 17, (255, 255, 255), True, "mm")
    T(810, 492, "唯一主按钮；其余全是文字链接", 12, (107, 118, 134))
    # product sketch, shifted right so it never covers the headline
    d.rounded_rectangle((1170, 150, 1410, 520), radius=28, fill=(255, 255, 255),
                        outline=(216, 224, 238), width=2)
    d.rounded_rectangle((1190, 200, 1390, 306), radius=12, fill=(247, 249, 252))
    T(1206, 218, "用药说明", 11, (107, 118, 134))
    d.ellipse((1190, 250, 1350, 410), fill=(234, 240, 255), outline=(47, 91, 234), width=3)
    T(1210, 320, "一次 1 片", 18, (18, 22, 28), True)
    d.ellipse((1330, 380, 1362, 412), fill=(255, 255, 255), outline=(47, 91, 234), width=3)
    T(1346, 396, "白", 10, (47, 91, 234), True, "mm")
    d.ellipse((1394, 452, 1442, 500), fill=(30, 138, 104))
    T(1418, 476, "开", 15, (255, 255, 255), True, "mm")
    T(1418, 516, "复制完点它", 12, (30, 138, 104), True, "ma")
    # proof strip
    for i, (v, lab) in enumerate([("46", "历史版本"), ("10", "套自检"), ("0", "联网权限"),
                                  ("77", "受管文件"), ("MIT", "许可")]):
        x = 810 + i * 138
        d.rounded_rectangle((x, 600, x + 126, 686), radius=16, fill=(255, 255, 255),
                            outline=(227, 232, 240))
        T(x + 16, 618, v, 22, (47, 91, 234), True)
        T(x + 16, 652, lab, 11, (107, 118, 134))
    T(810, 730, "不做什么，放在能力之后、下载之前", 14, (18, 22, 28), True)
    T(810, 758, "读不到图片里的字 · 没上架商店 · 剪贴板自动读是尽力而为", 13, (71, 81, 97))
    T(810, 816, "零外部资源：不引字体 / CSS / JS / 外链图片，网络差也不缺一块", 12, (107, 118, 134))
    T(810, 844, "深色 / 高对比 / 减少动效 / 跳过导航 / 可见焦点", 12, (107, 118, 134))
    out = os.path.join(OUT, name)
    os.makedirs(OUT, exist_ok=True)
    im.save(out)
    print(name, os.path.getsize(out), "B")
    return out


def main():
    desktop(False, "site_desktop.png")
    desktop(True, "site_dark.png")
    mobile("site_mobile.png")
    before_after("site_before_after.png")
    print("site previews done")


if __name__ == "__main__":
    main()
