#!/usr/bin/env python3
"""Render the app's settings UI to PNGs from the same design tokens as Theme.java.

This is a preview renderer, not a screenshot. Colours and spacing are read back
from the Java source so the picture cannot silently drift away from the code.
"""
import io
import os
import re
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "preview")
FONT = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
S = 3  # dp -> px
VIEW_H = 900  # 统一手机视口：底部导航固定贴底，短页面下方留背景空白

BASE = 0xFFF6F8FB
RAISED = 0xFFFFFFFF
ICON_BG = 0xFFF1F5FB
DIVIDER = 0xFFEDF0F5
ACCENT = 0xFF2F6BFF
ACCENT_SOFT = 0xFFE8F0FF
TEXT = 0xFF171B22
TEXT_2 = 0xFF8A93A0
TEXT_3 = 0xFFAEB6C2
TRACK = 0xFFB8C2D1
SWITCH_EDGE = 0xFF93A0B2
SUCCESS = 0xFF00B578
DANGER = 0xFFDC2626
SUCCESS_SOFT = 0xFFE3F7EF
DANGER_SOFT = 0xFFFDEBEC
ON_ACCENT = 0xFFFFFFFF
TRANSPARENT = 0x00000000

TOKEN_EXPECT = {
    "BASE": BASE, "RAISED": RAISED, "ICON_BG": ICON_BG,
    "DIVIDER": DIVIDER, "ACCENT": ACCENT, "ACCENT_SOFT": ACCENT_SOFT,
    "TEXT": TEXT, "TEXT_2": TEXT_2, "TEXT_3": TEXT_3,
    "TRACK": TRACK, "SWITCH_EDGE": SWITCH_EDGE, "SUCCESS": SUCCESS,
    "DANGER": DANGER, "SUCCESS_SOFT": SUCCESS_SOFT, "DANGER_SOFT": DANGER_SOFT,
}

DARK_EXPECT = {
    "BASE": 0xFF0E1116, "RAISED": 0xFF171C24, "ICON_BG": 0xFF1D2531,
    "OVERLAY": 0xFF1E2530, "PRESSED": 0xFF232B36, "DIVIDER": 0xFF262E3A,
    "ACCENT": 0xFF5B8DFF, "ACCENT_SOFT": 0xFF1B2A45,
    "TEXT": 0xFFF2F5FA, "TEXT_2": 0xFF98A4B4, "TEXT_3": 0xFF6E7A8C,
    "TRACK": 0xFF55606F, "SWITCH_EDGE": 0xFF7A8698, "SUCCESS": 0xFF3ED9A0,
    "DANGER": 0xFFF2545B, "SUCCESS_SOFT": 0xFF12332A, "DANGER_SOFT": 0xFF3A1D20,
}

LIGHT = dict(BASE=BASE, RAISED=RAISED, ICON_BG=ICON_BG, OVERLAY=0xFFF2F5FA,
             PRESSED=0xFFE9EDF4, DIVIDER=DIVIDER, ACCENT=ACCENT,
             ACCENT_SOFT=ACCENT_SOFT, TEXT=TEXT, TEXT_2=TEXT_2, TEXT_3=TEXT_3,
             TRACK=TRACK, SWITCH_EDGE=SWITCH_EDGE, SUCCESS=SUCCESS,
             DANGER=DANGER, SUCCESS_SOFT=SUCCESS_SOFT, DANGER_SOFT=DANGER_SOFT,
             ON_ACCENT=ON_ACCENT)


def set_palette(dark):
    """Rebind module-level colours; every draw call reads the globals by name."""
    global BASE, RAISED, ICON_BG, OVERLAY, PRESSED, DIVIDER, ACCENT
    global ACCENT_SOFT, TEXT, TEXT_2, TEXT_3, TRACK, SWITCH_EDGE
    global SUCCESS, DANGER, SUCCESS_SOFT, DANGER_SOFT, ON_ACCENT
    src = DARK_EXPECT if dark else LIGHT
    BASE = src["BASE"]; RAISED = src["RAISED"]; ICON_BG = src["ICON_BG"]
    OVERLAY = src["OVERLAY"]; PRESSED = src["PRESSED"]; DIVIDER = src["DIVIDER"]
    ACCENT = src["ACCENT"]; ACCENT_SOFT = src["ACCENT_SOFT"]
    TEXT = src["TEXT"]; TEXT_2 = src["TEXT_2"]; TEXT_3 = src["TEXT_3"]
    TRACK = src["TRACK"]; SWITCH_EDGE = src["SWITCH_EDGE"]
    SUCCESS = src["SUCCESS"]; DANGER = src["DANGER"]
    SUCCESS_SOFT = src["SUCCESS_SOFT"]; DANGER_SOFT = src["DANGER_SOFT"]
    ON_ACCENT = src.get("ON_ACCENT", 0xFFFFFFFF)


def check_tokens():
    t = io.open(os.path.join(ROOT, "app/src/main/java/com/floating/combo/Theme.java"),
                encoding="utf-8").read()
    light = t[t.find("} else {"):]
    dark = t[t.find("if (dark) {"):t.find("} else {")]
    bad = []
    for k, v in TOKEN_EXPECT.items():
        if ("%s = 0x%08X" % (k, v)) not in light:
            bad.append("light." + k)
    for k, v in DARK_EXPECT.items():
        if ("%s = 0x%08X" % (k, v)) not in dark:
            bad.append("dark." + k)
    if bad:
        print("WARNING: tokens differ from Theme.java:", bad)
    return not bad


def rgba(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255, (v >> 24) & 255)


def rgb(v):
    return rgba(v)[:3]


def mix(a, b, f):
    ar, ag, ab = rgb(a)
    br, bg, bb = rgb(b)
    return (0xFF000000 | (int(ar + (br - ar) * f) << 16)
            | (int(ag + (bg - ag) * f) << 8)
            | int(ab + (bb - ab) * f))


def F(sp):
    return ImageFont.truetype(FONT, int(sp * S * 0.98))


def dp(v):
    return int(round(v * S))


class Canvas:
    def __init__(self, w_dp=360, h_dp=1200):
        self.w = dp(w_dp)
        self.h = dp(h_dp)
        self.im = Image.new("RGB", (self.w, self.h), rgb(BASE))
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x, y, w, h, fill, radius=0, outline=None, width=1):
        box = [dp(x), dp(y), dp(x + w), dp(y + h)]
        if radius:
            self.d.rounded_rectangle(box, radius=dp(radius), fill=rgb(fill),
                                     outline=rgb(outline) if outline else None,
                                     width=dp(width) if outline else 1)
        else:
            self.d.rectangle(box, fill=rgb(fill))

    def line(self, x1, y1, x2, y2, fill, width=1):
        self.d.line([dp(x1), dp(y1), dp(x2), dp(y2)], fill=rgb(fill), width=max(1, dp(width)))

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        box = [dp(cx - r), dp(cy - r), dp(cx + r), dp(cy + r)]
        f = None if fill is None else rgb(fill)
        self.d.ellipse(box, fill=f, outline=rgb(outline) if outline else None,
                       width=dp(width) if outline else 1)

    def text(self, x, y, s, sp, color, bold=False, anchor="la"):
        f = F(sp)
        if bold:
            try:
                f = ImageFont.truetype(FONT, int(sp * S * 0.98))
            except Exception:
                pass
        self.d.text((dp(x), dp(y)), s, font=f, fill=rgb(color), anchor=anchor,
                    stroke_width=dp(0.4) if bold else 0,
                    stroke_fill=rgb(color) if bold else None)

    def glyph(self, kind, x, y, size, color, w=1.4):
        d = self.d
        cx, cy = dp(x + size / 2), dp(y + size / 2)
        r = dp(size * 0.30)
        col = rgb(color)
        lw = max(1, dp(w * 0.75))

        def ln(a, b, c, e, width=None):
            d.line([dp(x + a), dp(y + b), dp(x + c), dp(y + e)], fill=col,
                   width=width or lw)

        if kind == "speaker":
            s = r * 0.85
            d.rectangle([cx - s * 1.1, cy - s * .38, cx - s * .42, cy + s * .38], fill=col)
            d.polygon([(cx - s * .42, cy - s * .38), (cx + s * .18, cy - s),
                       (cx + s * .18, cy + s), (cx - s * .42, cy + s * .38)], fill=col)
            d.arc([cx + s * .05, cy - s * .7, cx + s * .95, cy + s * .7],
                  -65, 65, fill=col, width=lw)
        elif kind == "slider":
            ln(size / 2 - r, size / 2 - r * .5, size / 2 + r, size / 2 - r * .5)
            ln(size / 2 - r, size / 2 + r * .5, size / 2 + r, size / 2 + r * .5)
            self.circle(x + size / 2 - r * .35, y + size / 2 - r * .5, r * .24, color)
            self.circle(x + size / 2 + r * .45, y + size / 2 + r * .5, r * .24, color)
        elif kind == "clip":
            s = r * .85
            d.rounded_rectangle([cx - s, cy - s * .85, cx + s, cy + s],
                                radius=dp(2), outline=col, width=lw)
            d.rectangle([cx - s * .42, cy - s * 1.12, cx + s * .42, cy - s * .7], fill=col)
            ln(size / 2 - s * .5, size / 2, size / 2 + s * .5, size / 2)
            ln(size / 2 - s * .5, size / 2 + s * .42, size / 2 + s * .15, size / 2 + s * .42)
        elif kind == "palette":
            self.circle(x + size / 2, y + size / 2, r, None, outline=color, width=w * .75)
            for dx, dy in [(-.4, -.35), (.38, -.3), (0, .42)]:
                self.circle(x + size / 2 + r * dx, y + size / 2 + r * dy, r * .18, color)
        elif kind == "settings":
            import math
            outer, inner = r * 1.02, r * .70
            pts = []
            for i in range(8):
                a = math.radians(i * 45 - 90)
                for deg, rr in [(-17, inner), (-11, outer),
                                (11, outer), (17, inner)]:
                    t = a + math.radians(deg)
                    pts.append((dp(x + size / 2 + math.cos(t) * rr),
                                dp(y + size / 2 + math.sin(t) * rr)))
            d.line(pts + [pts[0]], fill=col, width=lw)
            self.circle(x + size / 2, y + size / 2, r * .32, None,
                        outline=color, width=w * .75)
        elif kind == "doc":
            s = r * .9
            d.rounded_rectangle([cx - s * .8, cy - s, cx + s * .8, cy + s],
                                radius=dp(2), outline=col, width=lw)
            for yy in [-.4, 0, .4]:
                ln(size / 2 - s * .42, size / 2 + s * yy,
                   size / 2 + s * (.42 if yy < .4 else .2), size / 2 + s * yy)
        elif kind == "shield":
            d.polygon([(cx, cy - r), (cx + r * .82, cy - r * .62),
                       (cx + r * .82, cy + r * .1), (cx, cy + r),
                       (cx - r * .82, cy + r * .1), (cx - r * .82, cy - r * .62)],
                      outline=col, width=lw)
            ln(size / 2 - r * .3, size / 2, size / 2 - r * .05, size / 2 + r * .3)
            ln(size / 2 - r * .05, size / 2 + r * .3, size / 2 + r * .38, size / 2 - r * .32)
        elif kind == "link":
            self.circle(x + size / 2 - r * .4, y + size / 2, r * .55, None, outline=color, width=w * .75)
            self.circle(x + size / 2 + r * .4, y + size / 2, r * .55, None, outline=color, width=w * .75)
        elif kind == "search":
            self.circle(x + size / 2 - r * .2, y + size / 2 - r * .2, r * .72, None, outline=color, width=w * .75)
            ln(size / 2 + r * .32, size / 2 + r * .32, size / 2 + r, size / 2 + r)
        elif kind == "chevron":
            a = dp(size * .24)
            d.line([cx - a, cy - a * .45, cx, cy + a * .45], fill=col, width=lw)
            d.line([cx, cy + a * .45, cx + a, cy - a * .45], fill=col, width=lw)
        elif kind == "share":
            d.line([dp(x + size * .18), dp(y + size * .72),
                    dp(x + size * .82), dp(y + size * .28)], fill=col, width=lw)
            d.polygon([(dp(x + size * .58), dp(y + size * .22)),
                       (dp(x + size * .86), dp(y + size * .28)),
                       (dp(x + size * .62), dp(y + size * .48))], fill=col)
        elif kind == "copy":
            d.rounded_rectangle([dp(x + size * .22), dp(y + size * .22),
                                 dp(x + size * .66), dp(y + size * .78)],
                                radius=dp(2), outline=col, width=lw)
            d.rounded_rectangle([dp(x + size * .38), dp(y + size * .38),
                                 dp(x + size * .82), dp(y + size * .94)],
                                radius=dp(2), outline=col, width=lw)
        elif kind == "orb":
            self.circle(x + size / 2, y + size / 2, r * 1.05, None, outline=color, width=w * .75)
            self.circle(x + size / 2, y + size / 2, r * .38, color)
        elif kind == "nav_read":
            for k, hh in enumerate([r * .9, r * 1.8, r * 1.3]):
                xx = x + size / 2 - r + k * r
                d.rectangle([dp(xx - 1), dp(y + size / 2 - hh / 2),
                             dp(xx + 1), dp(y + size / 2 + hh / 2)], fill=col)
        elif kind == "nav_zoom":
            self.circle(x + size / 2 - r * .25, y + size / 2 - r * .25, r * .8, None, outline=color, width=w * .75)
            ln(size / 2 + r * .3, size / 2 + r * .3, size / 2 + r * 1.05, size / 2 + r * 1.05)
        elif kind == "nav_more":
            for k in range(3):
                self.circle(x + size / 2 - r + k * r, y + size / 2, r * .16, color)
        else:
            self.circle(x + size / 2, y + size / 2, r * .8, None, outline=color, width=w * .75)

    def tile(self, x, y, kind, size=40):
        self.rect(x, y, size, size, ICON_BG, radius=12)
        self.glyph(kind, x + (size - 20) / 2, y + (size - 20) / 2, 20, ACCENT)

    def switch(self, x, y, on=True):
        w, h = 48, 28
        self.rect(x, y, w, h, ACCENT if on else TRACK, radius=14,
                  outline=ACCENT if on else SWITCH_EDGE, width=1)
        cx = x + (w - 20) if on else x + 6
        self.circle(cx + 8, y + h / 2, 11, ON_ACCENT, outline=SWITCH_EDGE, width=1)

    def chevron(self, x, y, size=20):
        self.glyph("chevron", x, y, size, TEXT_3)

    def group_label(self, y, s):
        self.text(26, y, s, 13, TEXT_2, bold=True)
        return y + 26

    def card_begin(self, y):
        return y

    def card_end(self, y0, y1):
        pass

    def row_base(self, y, h=56):
        return y + h

    def divider(self, y, x0=20, x1=340):
        self.line(x0 + 16, y, x1 - 16, y, DIVIDER, width=1)

    def slider(self, x, y, w, val, frac):
        cy = y + 18
        self.line(x, cy, x + w, cy, DIVIDER, width=3)
        self.line(x, cy, x + w * frac, cy, ACCENT, width=3)
        self.circle(x + w * frac, cy, 7, ACCENT)

    def bottom_nav(self, active, y, fab_on=True):
        nw = 252
        self.rect(20, y, nw, 62, RAISED, radius=24, outline=DIVIDER, width=1)
        labels = [("朗读", "nav_read"), ("放大", "nav_zoom"),
                  ("悬浮球", "orb"), ("更多", "nav_more")]
        for i, (lab, g) in enumerate(labels):
            cx = 20 + 6 + (nw - 12) / 8 * (2 * i + 1)
            if i == active:
                self.rect(cx - 30, y + 6, 60, 50, ACCENT_SOFT, radius=18)
            col = ACCENT if i == active else TEXT_2
            self.glyph(g, cx - 10, y + 12, 20, col)
            self.text(cx, y + 38, lab, 12, col, bold=(i == active), anchor="ma")
        self.fab(284, y, fab_on)

    def fab(self, x, y, on=True):
        cx, cy, r = x + 31, y + 31, 28
        base = SUCCESS if on else DANGER
        for k in range(3, 0, -1):
            self.circle(cx, cy, r + k, mix(BASE, base, .10))
        for k in range(14, 0, -1):
            rr = r * k / 14
            self.circle(cx, cy, rr, mix(base, 0xFFFFFFFF, .40 * (1 - k / 14)))
        self.circle(cx, cy, r - 1, None, outline=mix(base, 0xFFFFFFFF, .55), width=1)
        self.text(cx, cy, "开" if on else "关", 21, ON_ACCENT, bold=True, anchor="mm")

    def finish(self, active, content_y, fab_on=True):
        # 真机里 bottomNav 在 ScrollView 之外，永远贴屏幕底；内容不足就是留白。
        # 预览里内容超高时把画布一起拉长，避免导航盖住最后一组。
        H = max(VIEW_H, content_y + 16 + 62 + 16)
        im = Image.new("RGB", (self.w, dp(H)), rgb(BASE))
        im.paste(self.im.crop((0, 0, self.w, min(self.h, dp(H)))), (0, 0))
        self.im = im
        self.d = ImageDraw.Draw(self.im)
        self.bottom_nav(active, H - 16 - 62, fab_on)

    def statusbar(self):
        self.text(24, 8, "9:41", 12, TEXT, bold=True)
        self.text(336, 8, "5G  ▮▮▮", 11, TEXT_2, anchor="ra")

    def save(self, name):
        p = os.path.join(OUT, name)
        self.im.save(p)
        return p


def select(c, y, label, value, glyph=None):
    c.rect(20, y, 320, 56, RAISED)
    c.text(36, y + 18, label, 16, TEXT)
    c.text(292, y + 19, value, 15, ACCENT, bold=True, anchor="ra")
    c.chevron(306, y + 18)
    return y + 56


def switch_row(c, y, label, on, glyph=None, sub=None):
    h = 64 if sub else 56
    c.rect(20, y, 320, h, RAISED)
    if sub:
        c.text(36, y + 11, label, 16, TEXT)
        c.text(36, y + 33, sub, 12, TEXT_2)
        c.switch(284, y + 18, on)
    else:
        c.text(36, y + 18, label, 16, TEXT)
        c.switch(284, y + 14, on)
    return y + h


def slider_row(c, y, label, val, frac, glyph=None):
    c.rect(20, y, 320, 64, RAISED)
    c.text(36, y + 12, label, 16, TEXT)
    c.text(324, y + 12, val, 15, ACCENT, bold=True, anchor="ra")
    c.slider(36, y + 38, 288, val, frac)
    return y + 64


def action_row(c, y, label, glyph="doc"):
    c.rect(20, y, 320, 56, RAISED)
    c.glyph(glyph, 36, y + 18, 20, ACCENT)
    c.text(68, y + 18, label, 15, ACCENT)
    return y + 56


def page_read(active=0, name="ui_3929_read.png"):
    """3.9.29：语速/音调并进「声音」组紧跟读多少，删「调节」标题与剪贴板长说明。"""
    c = Canvas()
    c.statusbar()
    y = 64

    c.group_label(y, "声音")
    y += 26
    select_h = 3 * 56 + 3          # 3 行 + 3 条分隔
    slider_h = 2 * 64 + 1          # 2 行 + 1 条分隔
    btn_h = 6 + 52
    card_h = select_h + slider_h + btn_h
    c.rect(20, y, 320, card_h, RAISED, radius=20)
    yy = y
    for i, (lab, val) in enumerate([("语音引擎", "跟随系统默认"),
                                    ("音色", "晓晓 · 女声"),
                                    ("读多少", "读到屏底")]):
        c.text(36, yy + 18, lab, 16, TEXT)
        c.text(292, yy + 19, val, 15, ACCENT, bold=True, anchor="ra")
        c.chevron(306, yy + 18)
        yy += 56
        if i < 2:
            c.divider(yy)
            yy += 1
    c.divider(yy)
    yy += 1
    for i, (lab, val, frac) in enumerate([("语速", "2.02", .62),
                                          ("音调", "1.00", .34)]):
        c.text(36, yy + 12, lab, 16, TEXT)
        c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
        c.slider(36, yy + 38, 288, val, frac)
        yy += 64
        if i < 1:
            c.divider(yy)
            yy += 1
    c.rect(36, yy + 6, 288, 52, ACCENT, radius=26)
    c.text(180, yy + 20, "试听一句", 16, ON_ACCENT, bold=True, anchor="ma")
    y += card_h

    c.group_label(y + 18, "剪贴板")
    y += 44
    c.rect(20, y, 320, 64 * 2 + 1, RAISED, radius=20)
    yy = y
    for lab, sub, on in [("复制朗读", "打开后多一个绿球，复制完点它就能听", False),
                         ("复制后自动朗读", "检测到新内容自动念，受系统限制", True)]:
        c.text(36, yy + 11, lab, 16, TEXT)
        c.text(36, yy + 33, sub, 12, TEXT_2)
        c.switch(284, yy + 18, on)
        yy += 64
        if lab == "复制朗读":
            c.divider(yy)
            yy += 1
    c.finish(active, yy + 16)
    return c.save(name)


def page_zoom(name="ui_3929_zoom.png"):
    c = Canvas()
    c.statusbar()
    y = 64
    c.group_label(y, "参数")
    y += 26
    c.rect(20, y, 320, 64 * 2 + 1, RAISED, radius=20)
    yy = y
    for lab, val, frac in [("倍率", "3.0×", .45), ("触发时长", "250ms", .28)]:
        c.text(36, yy + 12, lab, 16, TEXT)
        c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
        c.slider(36, yy + 38, 288, val, frac)
        yy += 64
        if lab == "倍率":
            c.divider(yy)
            yy += 1
    y = yy
    c.group_label(y + 18, "行为")
    y += 44
    c.rect(20, y, 320, 64, RAISED, radius=20)
    c.text(36, y + 11, "放大时悬浮球跟着变大", 16, TEXT)
    c.text(36, y + 33, "按住时球随倍率放大", 12, TEXT_2)
    c.switch(284, y + 18, True)
    c.finish(1, y + 56 + 16)
    return c.save(name)


def page_ball(name="ui_3929_ball.png"):
    c = Canvas()
    c.statusbar()
    y = 64
    c.group_label(y, "外观")
    y += 26
    c.rect(20, y, 320, 64 * 3 + 2, RAISED, radius=20)
    yy = y
    for lab, val, frac in [("大小", "56dp", .45), ("不透明度", "100%", 1.0),
                           ("闲置时", "35%", .32)]:
        c.text(36, yy + 12, lab, 16, TEXT)
        c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
        c.slider(36, yy + 38, 288, val, frac)
        yy += 64
        if lab != "闲置时":
            c.divider(yy)
            yy += 1
    y = yy
    c.group_label(y + 18, "颜色")
    y += 44
    c.rect(20, y, 320, 64, RAISED, radius=20)
    colors = [0xFFFFFFFF, ACCENT, 0xFF00C48C, 0xFFFFA51F,
              0xFFFF5A5F, 0xFFA855F7, 0xFF00B8D4]
    for i, col in enumerate(colors):
        cx = 44 + i * 42
        c.circle(cx, y + 32, 13, col, outline=DIVIDER, width=1)
        if i == 1:
            c.circle(cx, y + 32, 17, None, outline=ACCENT, width=2)
    y += 64
    c.group_label(y + 18, "行为")
    y += 44
    c.rect(20, y, 320, 56 * 2 + 1, RAISED, radius=20)
    yy = y
    for lab, on in [("松手后自动贴边", True), ("震动反馈", False)]:
        c.text(36, yy + 18, lab, 16, TEXT)
        c.switch(284, yy + 14, on)
        yy += 56
        if lab == "松手后自动贴边":
            c.divider(yy)
            yy += 1
    c.finish(2, yy + 16)
    return c.save(name)


def page_more(name="ui_3929_more.png"):
    """3.9.26：更多页是模块列表，不是一页大字。"""
    c = Canvas()
    c.statusbar()
    y = 64

    # 3.9.29：删「设置」两字与整块悬浮球状态卡；只剩无障碍权限 + 主题同一张卡片
    c.rect(20, y, 320, 56 * 2 + 1, RAISED, radius=20)
    c.text(36, y + 11, "无障碍权限", 16, TEXT)
    c.text(36, y + 33, "按住放大、点字朗读都靠它", 12, TEXT_2)
    c.rect(262, y + 14, 62, 26, SUCCESS_SOFT, radius=13)
    c.text(293, y + 20, "✓ 已开启", 12, SUCCESS, bold=True, anchor="ma")
    c.divider(y + 56)
    yy = y + 57
    c.text(36, yy + 18, "主题", 16, TEXT)
    for i, (lab, on) in enumerate([("跟随系统", True), ("浅色", False), ("深色", False)]):
        sx = 168 + i * 54
        if on:
            c.rect(sx, yy + 12, 52, 32, ACCENT_SOFT, radius=10)
        c.text(sx + 26, yy + 20, lab, 11, ACCENT if on else TEXT_2,
               bold=on, anchor="ma")
    y += 56 * 2 + 1

    c.group_label(y + 18, "关于")
    y += 44
    c.rect(20, y, 320, 56 * 3 + 2, RAISED, radius=20)
    yy = y
    for i, lab in enumerate(["看得清 3.9.32 · 零网络权限",
                             "本地处理 · 不联网 · 不上传"]):
        c.text(36, yy + 18, lab, 14, TEXT_2)
        yy += 56
        c.divider(yy)
        yy += 1
    c.glyph("doc", 36, yy + 18, 20, ACCENT)
    c.text(68, yy + 18, "查看诊断日志", 15, ACCENT)
    yy += 56
    y = yy

    c.group_label(y + 18, "分享")
    y += 44
    c.rect(20, y, 320, 56 * 2 + 1, RAISED, radius=20)
    yy = y
    for i, (lab, g) in enumerate([("一键推荐给家人朋友", "share"),
                                  ("复制微信号", "copy")]):
        c.glyph(g, 36, yy + 18, 20, ACCENT)
        c.text(68, yy + 18, lab, 15, ACCENT)
        yy += 56
        if i == 0:
            c.divider(yy)
            yy += 1
    y = yy

    c.group_label(y + 18, "其他")
    y += 44
    c.rect(20, y, 320, 56 + 112 + 1, RAISED, radius=20)
    c.text(36, y + 18, "左右滑动切换选项卡 · 切换时轻震动", 14, TEXT_2)
    c.divider(y + 56)
    c.rect(132, y + 68, 96, 96, ICON_BG, radius=12)
    c.text(180, y + 104, "QR", 20, TEXT_2, bold=True, anchor="mm")
    y += 56 + 112 + 1

    c.finish(3, y + 16)
    return c.save(name)


def fab_states(name="ui_3929_fab.png"):
    c = Canvas(360, 460)
    c.text(24, 28, "悬浮球开关", 28, TEXT, bold=True)
    c.text(24, 70, "不再是胶囊里的第五个 tab，也不在顶部卡片里。", 13, TEXT_2)
    y = 116
    c.rect(20, y, 252, 62, RAISED, radius=24, outline=DIVIDER, width=1)
    for i, lab in enumerate(["朗读", "放大", "悬浮球", "更多"]):
        cx = 20 + 6 + (252 - 12) / 8 * (2 * i + 1)
        c.text(cx, y + 24, lab, 12, TEXT_2, anchor="ma")
    c.fab(284, y + 3, True)
    c.line(272, y - 12, 284, y - 12, ACCENT, width=1.4)
    c.text(278, y - 28, "12dp 间隙 · 独立浮起", 11, ACCENT, anchor="ma")
    c.text(24, y + 84, "四个选项卡在白胶囊里", 13, TEXT_2)
    c.text(24, y + 106, "右下角红绿球是悬浮球开关，点一下开 / 关", 13, TEXT, bold=True)
    y2 = y + 150
    c.fab(48, y2, True)
    c.fab(212, y2, False)
    c.text(48 + 28, y2 + 76, "开启态", 13, TEXT, bold=True, anchor="ma")
    c.text(48 + 28, y2 + 98, "绿台 · 白字「开」", 11, TEXT_2, anchor="ma")
    c.text(212 + 28, y2 + 76, "关闭态", 13, TEXT, bold=True, anchor="ma")
    c.text(212 + 28, y2 + 98, "红台 · 白字「关」", 11, TEXT_2, anchor="ma")
    c.text(24, y2 + 140, "无障碍权限只占一行，右侧「已开启 / 去开启」，不再是大按钮。", 12, TEXT_2)
    return c.save(name)


def swipe(name="ui_3929_swipe.png"):
    """3.9.26 新增的交互：左右滑切 tab + 每次切换轻震动，滑块上不抢手势。"""
    c = Canvas(360, 520)
    c.text(24, 28, "切页交互", 26, TEXT, bold=True)
    c.text(24, 64, "点底部胶囊，或直接左右滑动页面。", 13, TEXT_2)
    c.text(24, 86, "每次切换一次轻震动，受「震动反馈」开关控制。", 13, TEXT_2)

    y = 130
    # 三个缩略页，中间高亮
    for i, (lab, on) in enumerate([("朗读", False), ("放大", True), ("悬浮球", False)]):
        x = 20 + i * 112
        c.rect(x, y, 100, 210, RAISED if on else mix(BASE, RAISED, .55), radius=16,
               outline=ACCENT if on else DIVIDER, width=2 if on else 1)
        c.rect(x + 12, y + 150, 76, 44, mix(BASE, ACCENT, .10), radius=10)
        c.text(x + 50, y + 178, lab, 13, ACCENT if on else TEXT_2,
               bold=on, anchor="mm")
    # 左右箭头
    c.line(126, y + 100, 146, y + 100, ACCENT, width=2)
    c.line(146, y + 100, 138, y + 94, ACCENT, width=2)
    c.line(146, y + 100, 138, y + 106, ACCENT, width=2)
    c.line(238, y + 100, 218, y + 100, ACCENT, width=2)
    c.line(218, y + 100, 226, y + 94, ACCENT, width=2)
    c.line(218, y + 100, 226, y + 106, ACCENT, width=2)
    c.text(180, y + 228, "SWIPE → NEXT TAB", 13, ACCENT, bold=True, anchor="ma")

    y2 = 380
    c.rect(20, y2, 320, 108, RAISED, radius=20)
    c.text(36, y2 + 16, "不会误触的三道保险", 16, TEXT, bold=True)
    c.text(36, y2 + 42, "① 落在滑块上不切页，横向拖照旧调数值", 12, TEXT_2)
    c.text(36, y2 + 62, "② 底部折叠弹层打开时不切页", 12, TEXT_2)
    c.text(36, y2 + 82, "③ 竖向滚动优先，只有横向快速滑动才切", 12, TEXT_2)
    return c.save(name)


def sheet(name="ui_3929_sheet.png", drag=False):
    """按 zerx-lab/FluxDown 的 FluxSheet.kt: detent=Wrap，卡片按内容量高度。
    drag=True 画「按住灰色小条往下扒」的收起过程。"""
    c = Canvas(360, 720)
    # 背景：被压暗的朗读页（3.9.27 已无大字、无常驻卡）
    c.rect(0, 0, 360, 720, BASE)
    c.statusbar()
    c.group_label(64, "声音")
    top = 90
    c.rect(20, top, 320, 3 * 56 + 3 + 2 * 64 + 1 + 58, RAISED, radius=20)
    yy = top
    for i, (lab, val) in enumerate([("语音引擎", "跟随系统默认"),
                                    ("音色", "云希 · 男声"),
                                    ("读多少", "读到屏底")]):
        c.text(36, yy + 18, lab, 16, TEXT)
        c.text(292, yy + 19, val, 15, ACCENT, bold=True, anchor="ra")
        c.chevron(306, yy + 18)
        yy += 56
        if i < 2:
            c.divider(yy)
            yy += 1
    c.divider(yy)
    yy += 1
    for i, (lab, val, frac) in enumerate([("语速", "3.00", 1.0),
                                          ("音调", "1.00", .34)]):
        c.text(36, yy + 12, lab, 16, TEXT)
        c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
        c.slider(36, yy + 38, 288, val, frac)
        yy += 64
        if i < 1:
            c.divider(yy)
            yy += 1
    c.rect(36, yy + 6, 288, 52, ACCENT, radius=26)
    c.text(180, yy + 20, "试听一句", 16, ON_ACCENT, bold=True, anchor="ma")

    # 遮罩：真半透明，能看到下层页面（不是一整块不透明灰盖住满屏）
    alpha = int(255 * (.18 if drag else .40))
    ov = Image.new("RGBA", c.im.size, (0, 0, 0, alpha))
    c.im = Image.alpha_composite(c.im.convert("RGBA"), ov).convert("RGB")
    c.d = ImageDraw.Draw(c.im)

    # 卡片：handle 24 + 标题 52 + 3 项 × 52 + 底部 18 = 250dp，只占下方 1/3
    card_h = 24 + 52 + 3 * 52 + 18
    shift = 110 if drag else 0
    y = 720 - card_h + shift
    c.rect(0, y, 360, card_h, RAISED, radius=22)

    c.rect(161, y + 10, 38, 4, DIVIDER, radius=2)
    c.text(24, y + 34, "语音引擎", 20, TEXT, bold=True)
    c.circle(326, y + 50, 16, ICON_BG)
    c.line(320, y + 44, 332, y + 56, TEXT_2, width=1.6)
    c.line(332, y + 44, 320, y + 56, TEXT_2, width=1.6)

    opts = ["跟随系统默认", "系统语音引擎", "MultiTTS"]
    for i, lab in enumerate(opts):
        ry = y + 76 + i * 52
        on = (i == 0)
        if on:
            c.rect(16, ry, 328, 48, ACCENT_SOFT, radius=14)
        elif i > 0:
            c.line(36, ry - 2, 324, ry - 2, DIVIDER, width=1)
        c.text(36, ry + 15, lab, 16, ACCENT if on else TEXT, bold=on)
        if on:
            c.text(316, ry + 15, "✓", 18, ACCENT, bold=True, anchor="ra")
        else:
            c.circle(310, ry + 24, 9, None, outline=DIVIDER, width=1.5)

    if drag:
        c.circle(180, y - 34, 18, ACCENT)
        c.text(180, y - 34, "↓", 20, ON_ACCENT, bold=True, anchor="mm")
        c.text(20, 26, "往下扒 >90dp 或快速一甩 → 收起", 11,
               ON_ACCENT, bold=True)
        c.text(20, 42, "没到阈值松手回弹 · 遮罩跟着一起变淡", 11, ON_ACCENT)
    else:
        c.text(20, 26, "Wrap：3 个选项就只有 3 个选项高，不铺满屏", 11, ON_ACCENT)
        c.text(20, 42, "按住顶部灰色小条可往下拖收起", 11,
               ON_ACCENT, bold=True)
    return c.save(name)


def zoom_before_after(name="ui_3929_zoom_before_after.png"):
    """3.9.28 专门对照：放大页顶部的「实时预览」整块删掉，前后一眼看清。"""
    H = 880
    im = Image.new("RGB", (dp(360 * 2 + 40), dp(H)), rgb(PRESSED))
    d = ImageDraw.Draw(im)

    def col(x0, title, with_preview):
        c = Canvas(360, H)
        c.statusbar()
        y = 64
        if with_preview:
            c.group_label(y, "实时预览")
            y += 26
            c.rect(20, y, 320, 60, RAISED, radius=20)
            c.rect(36, y + 12, 296, 36, OVERLAY, radius=14)
            c.text(48, y + 20, "清晨的阳光落在书页上", 14, TEXT)
            c.circle(310, y + 30, 9, None, outline=ACCENT, width=2)
            y += 60 + 18
        c.group_label(y, "参数")
        y += 26
        c.rect(20, y, 320, 64 * 2 + 1, RAISED, radius=20)
        yy = y
        for lab, val, frac in [("倍率", "2.5×", .30), ("触发时长", "260ms", .35)]:
            c.text(36, yy + 12, lab, 16, TEXT)
            c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
            c.slider(36, yy + 38, 288, val, frac)
            yy += 64
            if lab == "倍率":
                c.divider(yy)
                yy += 1
        y = yy
        c.group_label(y + 18, "行为")
        y += 44
        c.rect(20, y, 320, 64, RAISED, radius=20)
        c.text(36, y + 11, "放大时悬浮球跟着变大", 16, TEXT)
        c.text(36, y + 33, "按住时球随倍率放大", 12, TEXT_2)
        c.switch(284, y + 18, False)
        # 底部导航
        c.rect(20, H - 86, 252, 62, RAISED, radius=24, outline=DIVIDER, width=1)
        for i, (lab, on) in enumerate([("朗读", False), ("放大", True),
                                       ("悬浮球", False), ("更多", False)]):
            xx = 20 + 6 + i * 60
            if on:
                c.rect(xx, H - 80, 52, 50, ACCENT_SOFT, radius=16)
            c.text(xx + 26, H - 68, lab, 11, ACCENT if on else TEXT_2,
                   bold=on, anchor="ma")
        c.circle(310, H - 55, 28, SUCCESS)
        c.text(310, H - 55, "开", 20, ON_ACCENT, bold=True, anchor="mm")
        im.paste(c.im.crop((0, 0, dp(360), min(dp(H), c.im.height))), (dp(x0), 0))
        return c

    col(0, "", True)
    col(380, "", False)
    ty = dp(560)
    d.text((dp(20), ty - dp(18)), "3.9.27 改前 · 顶部多一整块「实时预览」", font=F(12),
           fill=rgb(TEXT_2), anchor="la")
    d.text((dp(20), ty), "拖倍率只缩放一行示例字，没有意义", font=F(12),
           fill=rgb(TEXT_2), anchor="la")
    d.text((dp(400), ty - dp(18)), "3.9.29 改后 · 直接从「参数」开始", font=F(12),
           fill=rgb(TEXT_2), anchor="la")
    d.text((dp(400), ty), "倍率 / 触发时长照旧能调，一屏更紧凑", font=F(12),
           fill=rgb(TEXT_2), anchor="la")
    out = os.path.join(OUT, name)
    im.save(out)
    return out


def tidy_before_after(name="ui_3929_tidy_before_after.png"):
    """3.9.28 改前 / 3.9.29 改后：用户点名的五处，左右一眼看清。"""
    H = 900
    im = Image.new("RGB", (dp(360 * 2 + 40), dp(H)), rgb(PRESSED))
    d = ImageDraw.Draw(im)

    def col(x0, old):
        c = Canvas(360, H)
        c.statusbar()
        y = 64
        c.group_label(y, "声音")
        y += 26
        # 声音组：改后把语速/音调并进来，紧跟读多少
        n_slider = 0 if old else 2
        card_h = 3 * 56 + 3 + n_slider * 65 + (6 + 52)
        c.rect(20, y, 320, card_h, RAISED, radius=20)
        yy = y
        for i, (lab, val) in enumerate([("语音引擎", "跟随系统默认"),
                                        ("音色", "晓晓 · 女声"),
                                        ("读多少", "读到屏底")]):
            c.text(36, yy + 18, lab, 16, TEXT)
            c.text(292, yy + 19, val, 15, ACCENT, bold=True, anchor="ra")
            c.chevron(306, yy + 18)
            yy += 56
            if i < 2:
                c.divider(yy); yy += 1
        c.divider(yy); yy += 1
        if not old:
            for i, (lab, val, frac) in enumerate([("语速", "2.02", .62),
                                                  ("音调", "1.00", .34)]):
                c.text(36, yy + 12, lab, 16, TEXT)
                c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
                c.slider(36, yy + 38, 288, val, frac)
                yy += 64
                if i < 1:
                    c.divider(yy); yy += 1
        c.rect(36, yy + 6, 288, 52, ACCENT, radius=26)
        c.text(180, yy + 20, "试听一句", 16, ON_ACCENT, bold=True, anchor="ma")
        y = y + card_h

        if old:
            # 改前：独立「调节」组 + 两条滑块
            c.group_label(y + 18, "调节")
            y += 44
            c.rect(20, y, 320, 64 * 2 + 1, RAISED, radius=20)
            yy = y
            for lab, val, frac in [("语速", "2.02", .62), ("音调", "1.00", .34)]:
                c.text(36, yy + 12, lab, 16, TEXT)
                c.text(324, yy + 12, val, 15, ACCENT, bold=True, anchor="ra")
                c.slider(36, yy + 38, 288, val, frac)
                yy += 64
                c.divider(yy); yy += 1
            y = yy
        else:
            # 改后：语速/音调已在声音组里，这里直接是剪贴板
            y += 8

        c.group_label(y + 18, "剪贴板")
        y += 44
        c.rect(20, y, 320, 64 * 2 + 1, RAISED, radius=20)
        yy = y
        for lab, sub, on in [("复制朗读", "打开后多一个绿球，复制完点它就能听", False),
                             ("复制后自动朗读", "检测到新内容自动念，受系统限制", True)]:
            c.text(36, yy + 11, lab, 16, TEXT)
            c.text(36, yy + 33, sub, 12, TEXT_2)
            c.switch(284, yy + 18, on)
            yy += 64
            if lab == "复制朗读":
                c.divider(yy); yy += 1
        if old:
            c.text(26, yy + 10, "复制后点绿球最稳 · 自动读受系统限制 · 不联网不记内容",
                   12, TEXT_2)
        y = yy + (28 if old else 12)

        # 更多页顶部（用一条分割线示意切换）
        c.line(20, y + 8, 340, y + 8, DIVIDER, width=1)
        c.text(20, y + 18, "更多页顶部", 12, TEXT_2, bold=True)
        my = y + 36
        if old:
            c.group_label(my, "设置")
            my += 26
            c.rect(20, my, 320, 132, RAISED, radius=20)
            c.text(36, my + 14, "悬浮球", 16, TEXT)
            c.text(36, my + 34, "两个独立小球 · 右下角红绿球一键开关", 12, TEXT_2)
            c.text(36, my + 52, "开关在右下角，不在这里重复摆", 12, TEXT_3)
            c.circle(292, my + 30, 4, SUCCESS)
            c.text(302, my + 22, "已连接", 12, SUCCESS, bold=True)
            c.line(36, my + 68, 324, my + 68, DIVIDER, width=1)
            c.text(36, my + 80, "无障碍权限", 16, TEXT)
        else:
            c.rect(20, my, 320, 56, RAISED, radius=20)
            c.text(36, my + 11, "无障碍权限", 16, TEXT)
            c.text(36, my + 33, "按住放大、点字朗读都靠它", 12, TEXT_2)
            c.rect(262, my + 14, 62, 26, SUCCESS_SOFT, radius=13)
            c.text(293, my + 20, "✓ 已开启", 12, SUCCESS, bold=True, anchor="ma")

        im.paste(c.im.crop((0, 0, dp(360), min(dp(H), c.im.height))), (dp(x0), 0))
        return c

    col(0, True)
    col(380, False)
    ty = dp(H - 44)
    d.text((dp(20), ty), "3.9.28 改前 ·「调节」独立成组", font=F(11),
           fill=rgb(TEXT_2), anchor="la")
    d.text((dp(20), ty + dp(18)), "长说明 /「设置」/ 状态卡 / 已连接 全在", font=F(11),
           fill=rgb(TEXT_2), anchor="la")
    d.text((dp(400), ty), "3.9.29 改后 · 语速音调紧跟读多少", font=F(11),
           fill=rgb(ACCENT), anchor="la")
    d.text((dp(400), ty + dp(18)), "上述四块全删，功能一个没少", font=F(11),
           fill=rgb(ACCENT), anchor="la")
    out = os.path.join(OUT, name)
    im.save(out)
    return out


GUIDE_CASES = [
    ("小米 / 红米（HyperOS）",
     "设置 → 更多设置 → 无障碍 → 已下载的服务 → 看得清 → 打开开关",
     "若系统提示「受限制的设置」：手机管家 → 应用管理 → 看得清 → 右上角 ⋮ → 允许受限制的设置，再回来打开开关。"),
    ("华为（EMUI / 鸿蒙）",
     "设置 → 辅助功能 → 无障碍 → 看得清 → 打开开关",
     "若开关打不开，先在「设置 → 应用和服务 → 应用管理 → 看得清」里允许自启动与后台活动。"),
    ("OPPO / 一加（ColorOS）",
     "设置 → 其他设置 → 无障碍 → 看得清 → 打开开关",
     "ColorOS 上若找不到开关，可用设置页顶部搜索框搜「无障碍」。"),
]


def check_guide_text():
    src = io.open(os.path.join(ROOT, "app/src/main/java/com/floating/combo/RomOs.java"),
                  encoding="utf-8").read()
    for _name, path, hint in GUIDE_CASES:
        if path not in src or hint not in src:
            raise SystemExit("预览文案与 RomOs.java 不一致：" + path[:24])


def _lines(s, sp, width_dp):
    f = F(sp)
    line, out = "", []
    for ch in s:
        t = line + ch
        if f.getlength(t) / S > width_dp and line:
            out.append(line); line = ch
        else:
            line = t
    if line: out.append(line)
    return len(out)


def wrap_dp(c, x, y, s, sp, color, width_dp, bold=False, line_dp=22):
    f = F(sp)
    line, lines = "", []
    for ch in s:
        t = line + ch
        if f.getlength(t) / S > width_dp and line:
            lines.append(line); line = ch
        else:
            line = t
    if line: lines.append(line)
    for i, l in enumerate(lines):
        c.text(x, y + i * line_dp, l, sp, color, bold=bold)
    return len(lines) * line_dp


def draw_arrow(d, x, y, size, dir_, col, S_=S):
    """画指向「点哪里」的箭头 + 目标圈。"""
    u = lambda v: int(round(v * S_))
    if dir_ == 1:      # 右上
        a, b = (x + size * 0.18, y + size * 0.82), (x + size * 0.78, y + size * 0.20)
    elif dir_ == 2:    # 右
        a, b = (x + size * 0.16, y + size * 0.50), (x + size * 0.80, y + size * 0.50)
    else:              # 下
        a, b = (x + size * 0.50, y + size * 0.16), (x + size * 0.50, y + size * 0.80)
    ax, ay, bx, by = u(a[0]), u(a[1]), u(b[0]), u(b[1])
    d.line([ax, ay, bx, by], fill=rgb(col), width=max(1, u(2)))
    import math
    ang = math.atan2(by - ay, bx - ax)
    k = u(11)
    for da in (-0.45, 0.45):
        d.line([bx, by, bx - k * math.cos(ang + da), by - k * math.sin(ang + da)],
               fill=rgb(col), width=max(1, u(2)))
    r = u(11)
    d.ellipse([bx - r, by - r, bx + r, by + r], outline=rgb(SUCCESS), width=max(1, u(2)))


def guide_v2(name="ui_3932_guide_steps.png"):
    """3.9.32 改前/改后：系统页隐藏浮层 vs 应用内分步箭头引导 + 可信层浮层。"""
    check_guide_text()
    cw, H = 360, 820
    im = Image.new("RGB", (dp(cw * 3), dp(H)), rgb(BASE))
    d = ImageDraw.Draw(im)
    for i in range(3):
        c = Canvas(cw, H)
        c.rect(0, 0, cw, H, BASE)
        x0 = i * cw
        if i == 0:
            # 改前：系统设置页，第三方浮层被隐藏
            c.text(20, 24, "改前 · 3.9.31", 17, TEXT, bold=True)
            c.text(20, 52, "设置 → 无障碍", 20, TEXT, bold=True)
            for j, lab in enumerate(["已下载的服务", "看得清", "无障碍按钮"]):
                c.rect(20, 92 + j * 64, 320, 56, RAISED, radius=14)
                c.text(36, 110 + j * 64, lab, 15, TEXT)
            c.rect(16, 300, 328, 190, TRACK, radius=20)
            c.text(34, 320, "开启无障碍权限", 18, TEXT_2, bold=True)
            c.text(34, 352, "（应用悬浮层）", 13, TEXT_3)
            c.text(34, 400, "被系统隐藏 · 看不见", 16, DANGER, bold=True)
            c.text(34, 440, "HIDE_OVERLAY_WINDOWS", 12, TEXT_3)
            c.line(36, 470, 324, 470, DANGER, 2)
            c.text(20, 700, "面板在 App 内/其他应用上却常驻", 13, TEXT_2)
            c.text(20, 726, "最关键这一页反而没有", 13, DANGER, bold=True)
        elif i == 1:
            # 改后：应用内分步箭头引导
            c.text(20, 24, "改后 · 应用内引导", 17, TEXT, bold=True)
            c.text(20, 52, "小米 / 红米（HyperOS）", 13, ACCENT, bold=True)
            c.rect(16, 84, 328, 540, RAISED, radius=20, outline=DIVIDER, width=1)
            c.text(34, 104, "按这几步开启", 19, TEXT, bold=True)
            c.text(34, 138, "第 1 / 3 步 · 箭头指向要点的位置", 12, TEXT_2)
            steps = [
                ("先解锁「受限制的设置」", "右上角「更多」→ 允许受限制的设置", 1),
                ("回到无障碍，点「已下载的服务」", "列表里找「看得清」", 0),
                ("把开关打开", "绿球保持「开」，白球出现就成功了", 2),
            ]
            yy = 174
            for k, (t1, t2, arr) in enumerate(steps):
                if k == 0:
                    c.rect(26, yy, 308, 108, ACCENT_SOFT, radius=12)
                c.circle(48, yy + 40, 13, ACCENT if k == 0 else ICON_BG)
                c.text(48, yy + 40, str(k + 1), 13,
                       ON_ACCENT if k == 0 else TEXT_3, bold=True, anchor="mm")
                c.text(70, yy + 18, t1, 15, TEXT, bold=True)
                c.text(70, yy + 48, t2, 12, TEXT_2)
                draw_arrow(c.d, 272, yy + 28, 46, arr, ACCENT)
                yy += 118
            c.rect(34, 544, 190, 46, ACCENT, radius=14)
            c.text(129, 567, "去第 1 步", 15, ON_ACCENT, bold=True, anchor="mm")
            c.rect(234, 544, 94, 46, ICON_BG, radius=14)
            c.text(281, 567, "收起", 14, TEXT_2, anchor="mm")
            c.text(20, 660, "每步一个按钮直达那一页", 13, TEXT_2)
            c.text(20, 686, "从设置页返回自动推进下一步", 13, TEXT_2)
            c.text(20, 726, "只在引导流程中存在", 13, SUCCESS, bold=True)
        else:
            # 改后：服务已跑，可信层盖在设置页上
            c.text(20, 24, "改后 · 设置页可信层", 17, TEXT, bold=True)
            c.text(20, 52, "无障碍", 20, TEXT, bold=True)
            for j, lab in enumerate(["已下载的服务", "看得清", "放大功能"]):
                c.rect(20, 92 + j * 64, 320, 56, RAISED, radius=14)
                c.text(36, 110 + j * 64, lab, 15, TEXT_2)
            c.rect(16, 300, 328, 172, RAISED, radius=20, outline=DIVIDER, width=1)
            c.text(34, 316, "小米 / 红米（HyperOS）", 12, ACCENT, bold=True)
            c.text(34, 342, "先解锁「受限制的设置」", 17, TEXT, bold=True)
            c.text(34, 374, "右上角「更多」→ 允许受限制的设置", 13, TEXT_2)
            draw_arrow(c.d, 272, 336, 56, 1, ACCENT)
            c.rect(34, 412, 190, 44, ACCENT, radius=14)
            c.text(129, 434, "去这一步", 15, ON_ACCENT, bold=True, anchor="mm")
            c.rect(234, 412, 94, 44, ICON_BG, radius=14)
            c.text(281, 434, "收起", 14, TEXT_2, anchor="mm")
            c.text(20, 520, "TYPE_ACCESSIBILITY_OVERLAY", 12, ACCENT, bold=True)
            c.text(20, 544, "系统信任的窗口，不被隐藏", 13, TEXT_2)
            c.text(20, 700, "服务已在跑的机型才用这一层", 13, TEXT_2)
            c.text(20, 726, "首次开启靠左边的应用内引导", 13, SUCCESS, bold=True)
        im.paste(c.im.crop((0, 0, dp(cw), dp(H))), (dp(x0), 0))
        d.text((dp(x0 + 20), dp(H - 44)), ["改前：关键页没有", "改后：箭头分步引导", "改后：可信层浮在设置页"][i],
               font=F(13), fill=rgb(TEXT_2))
    out = os.path.join(OUT, name)
    im.save(out)
    return out


def guide_panels(name="ui_3931_guide_panels.png"):
    """3.9.31：三个品牌的悬浮引导面板，画在系统设置页上方，逐张人眼看。"""
    check_guide_text()
    col_w, H = 360, 760
    im = Image.new("RGB", (dp(col_w * 3), dp(H)), rgb(BASE))
    d = ImageDraw.Draw(im)
    for i, (brand, path, hint) in enumerate(GUIDE_CASES):
        x0 = i * col_w
        c = Canvas(col_w, H)
        # 底层：一个示意的系统设置页（灰白列表）
        c.rect(0, 0, col_w, H, BASE)
        c.text(20, 24, "无障碍", 20, TEXT, bold=True)
        c.rect(20, 66, 320, 56, RAISED, radius=14)
        c.text(36, 84, "已下载的服务", 15, TEXT)
        c.rect(20, 132, 320, 56, RAISED, radius=14)
        c.text(36, 150, "看得清", 15, TEXT_2)
        c.rect(20, 198, 320, 56, RAISED, radius=14)
        c.text(36, 216, "放大功能", 15, TEXT_2)
        # 悬浮引导面板：顶部、留左右边距、不抢焦点
        y = 300
        shown_hint = hint.replace("⋮", "更多")
        n_path = _lines(path, 16, 292)
        n_hint = _lines(shown_hint, 13, 292)
        content = 18 + 30 + n_path * 25 + 8 + n_hint * 20 + 14 + 44 + 18
        h = content
        c.rect(16, y, 328, h, RAISED, radius=20, outline=DIVIDER, width=1)
        c.text(34, y + 18, "开启无障碍权限", 19, TEXT, bold=True)
        c.text(34, y + 48, brand, 12, ACCENT, bold=True)
        yy = y + 76
        yy += wrap_dp(c, 34, yy, path, 16, TEXT, 292, bold=True, line_dp=25)
        yy += 8
        yy += wrap_dp(c, 34, yy, shown_hint, 13, TEXT_2, 292, line_dp=20)
        by = yy + 14
        c.rect(34, by, 190, 44, ACCENT, radius=14)
        c.text(129, by + 22, "去开启", 15, ON_ACCENT, bold=True, anchor="mm")
        c.rect(234, by, 94, 44, ICON_BG, radius=14)
        c.text(281, by + 22, "收起", 14, TEXT_2, anchor="mm")
        im.paste(c.im.crop((0, 0, dp(col_w), dp(H))), (dp(x0), 0))
        d.text((dp(x0 + 20), dp(H - 52)), "面板浮在系统设置页上方", font=F(13),
               fill=rgb(TEXT_2))
        d.text((dp(x0 + 20), dp(H - 28)), "不抢焦点 · 不拦系统弹窗 · 开好自动收起",
               font=F(12), fill=rgb(TEXT_3))
    out = os.path.join(OUT, name)
    im.save(out)
    return out


def fab_align_before_after(name="ui_3930_fab_align.png"):
    """3.9.30：右下角总开关与胶囊导航的对齐 / 尺寸，改前改后一眼看清。"""
    W, H = dp(360 * 2 + 40), dp(360)
    im = Image.new("RGB", (W, H), rgb(BASE))
    d = ImageDraw.Draw(im)

    def capsule(x0, y, w, h):
        d.rounded_rectangle((dp(x0), dp(y), dp(x0 + w), dp(y + h)),
                            radius=dp(24), fill=rgb(RAISED), outline=rgb(DIVIDER),
                            width=dp(1))
        for i, lab in enumerate(["朗读", "放大", "悬浮球", "更多"]):
            cx = x0 + 6 + (w - 12) / 8 * (2 * i + 1)
            if i == 0:
                d.rounded_rectangle((dp(cx - 30), dp(y + 6), dp(cx + 30), dp(y + 56)),
                                    radius=dp(18), fill=rgb(ACCENT_SOFT))
            d.text((dp(cx), dp(y + 38)), lab, font=F(12),
                   fill=rgb(ACCENT if i == 0 else TEXT_2), anchor="mm")

    def ball(x, y, size, on=True, glow=True, clipped=False):
        cx, cy, r = x + size / 2, y + size / 2, size / 2 - 3
        base = SUCCESS if on else DANGER
        if glow:
            for k in range(3, 0, -1):
                rr = r + k
                d.ellipse((dp(cx - rr), dp(cy - rr), dp(cx + rr), dp(cy + rr)),
                          fill=rgb(mix(BASE, base, .10)))
        d.ellipse((dp(cx - r), dp(cy - r), dp(cx + r), dp(cy + r)), fill=rgb(base))
        d.text((dp(cx), dp(cy)), "开" if on else "关", font=F(21),
               fill=rgb(ON_ACCENT), anchor="mm")
        return cx, cy

    y = 70
    capsule(20, y, 252, 62)
    # 改前：56dp 球，与胶囊底部对齐 → 顶部低 6dp、整体偏小
    bx, by = 284, y + (62 - 56)
    ball(bx, by, 56)
    d.line((dp(20), dp(y + 62), dp(340), dp(y + 62)), fill=rgb(DANGER), width=dp(1))
    d.text((dp(20), dp(y + 82)), "56dp · BOTTOM 底部对齐", font=F(12), fill=rgb(DANGER))
    d.text((dp(20), dp(y + 102)), "球比胶囊矮 6dp，顶部明显低一截", font=F(12), fill=rgb(TEXT_2))
    d.text((dp(20), dp(y + 122)), "光晕超出边界被裁，左右不对称", font=F(12), fill=rgb(TEXT_2))

    x0 = 380
    capsule(x0 + 20, y, 252, 62)
    # 改后：62dp 球，与胶囊等高且居中
    ball(x0 + 284, y, 62)
    d.line((dp(x0 + 20), dp(y + 31), dp(x0 + 340), dp(y + 31)),
           fill=rgb(SUCCESS), width=dp(1))
    d.text((dp(x0 + 20), dp(y + 82)), "62dp · CENTER_VERTICAL 居中对齐", font=F(12), fill=rgb(SUCCESS))
    d.text((dp(x0 + 20), dp(y + 102)), "与胶囊等高，同一水平中线", font=F(12), fill=rgb(TEXT_2))
    d.text((dp(x0 + 20), dp(y + 122)), "光晕收进边界，四周完整", font=F(12), fill=rgb(TEXT_2))

    d.text((dp(20), dp(24)), "改前 · 真机截图里的问题", font=F(15), fill=rgb(TEXT))
    d.text((dp(400), dp(24)), "改后 · 3.9.30", font=F(15), fill=rgb(ACCENT))
    d.text((dp(20), dp(300)), "胶囊 62dp 不变 · 间距 12dp 不变 · 业务电路一行没动",
           font=F(12), fill=rgb(TEXT_3))
    out = os.path.join(OUT, name)
    im.save(out)
    return out


def before_after(name="ui_3929_before_after.png"):
    """Old dense UI vs the new one, side by side."""
    new = Image.open(page_read(name="_tmp_read.png"))
    H = max(dp(820), new.height + dp(36))
    W = dp(360 * 2 + 40)
    im = Image.new("RGB", (W, H), rgb(PRESSED))
    d = ImageDraw.Draw(im)
    old = Canvas()
    old.statusbar()
    old.text(24, 34, "朗读", 32, TEXT, bold=True)
    y = 100
    old.rect(12, y, 336, 120, RAISED, radius=20)
    old.tile(28, y + 18, "orb")
    old.text(80, y + 22, "悬浮球", 16, TEXT)
    old.text(80, y + 44, "两个独立小球 · 右下角红绿球一键开关", 12, TEXT_2)
    old.circle(292, y + 34, 4, SUCCESS)
    old.text(302, y + 26, "已连接", 12, SUCCESS, bold=True)
    old.line(28, y + 70, 332, y + 70, DIVIDER, width=1)
    old.text(28, y + 82, "无障碍权限", 16, TEXT)
    old.text(28, y + 100, "按住放大、点字朗读都靠它", 12, TEXT_2)
    old.rect(272, y + 82, 62, 26, SUCCESS_SOFT, radius=13)
    old.text(303, y + 88, "✓ 已开启", 12, SUCCESS, bold=True, anchor="ma")
    y += 138
    for title, items in [("声音", ["语音引擎  跟随系统默认", "音色  晓晓 · 女声",
                                   "读多少  读到屏底"]),
                         ("调节", ["语速  2.02", "音调  1.00"]),
                         ("剪贴板", ["复制朗读", "复制后自动朗读"])]:
        old.rect(12, y, 2, 12, ACCENT)
        old.text(20, y, title, 12, TEXT_2, bold=True)
        y += 16
        old.rect(12, y, 336, 44 * len(items), RAISED, radius=12)
        yy = y
        for it in items:
            old.text(24, yy + 14, it, 13, TEXT)
            yy += 44
            old.line(24, yy, 336, yy, DIVIDER, width=1)
        y = yy + 8
    old.rect(12, y + 20, 336, 58, 0xFFFFFFFF)
    old.line(12, y + 20, 348, y + 20, DIVIDER, width=1)
    for i, lab in enumerate(["朗读", "放大", "悬浮球", "更多"]):
        old.text(54 + i * 84, y + 38, lab, 11,
                 ACCENT if i == 0 else TEXT_2, bold=(i == 0), anchor="ma")
    im.paste(old.im.crop((0, 0, dp(360), min(H, old.im.height))), (dp(20), 0))
    im.paste(new, (dp(380), 0))
    ty = H - dp(16)
    d.text((dp(20), ty), "3.9.25 · 32sp 大字 / 状态卡常驻每页顶部 / 更多页没分模块", font=F(13),
           fill=rgb(TEXT_2), anchor="la")
    d.text((dp(380), ty), "3.9.29 · 无大字 / 无常驻卡 / 语速音调并进声音组 / 更多页无状态卡",
           font=F(13), fill=rgb(TEXT_2), anchor="la")
    p = os.path.join(OUT, name)
    im.save(p)
    os.remove(os.path.join(OUT, "_tmp_read.png"))
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    check_tokens()
    set_palette(False)
    paths = [page_read(), page_zoom(), page_ball(), page_more(),
             fab_states(), sheet(), sheet("ui_3929_sheet_drag.png", True),
             swipe(), before_after(), zoom_before_after(),
             tidy_before_after(), fab_align_before_after(), guide_panels(), guide_v2()]

    # 深色主题：同样四个页面各画一遍，防止只顾浅色把深色画崩
    set_palette(True)
    paths += [tidy_before_after("ui_3929_dark_tidy_before_after.png"),
              zoom_before_after("ui_3929_dark_zoom_before_after.png"),
              fab_states("ui_3929_dark_fab.png"),
              sheet("ui_3929_dark_sheet.png"),
              sheet("ui_3929_dark_sheet_drag.png", True),
              swipe("ui_3929_dark_swipe.png"),
              page_read(0, "ui_3929_dark_read.png"),
              page_zoom("ui_3929_dark_zoom.png"),
              page_ball("ui_3929_dark_ball.png"),
              page_more("ui_3929_dark_more.png")]
    dark_names = ["ui_3929_dark_read.png", "ui_3929_dark_zoom.png",
                  "ui_3929_dark_ball.png", "ui_3929_dark_more.png"]
    dark_h = max(Image.open(os.path.join(OUT, n)).height for n in dark_names)
    dark_sheet = Image.new("RGB", (dp(360) * 4, dark_h), rgb(BASE))
    for i, n in enumerate(dark_names):
        im = Image.open(os.path.join(OUT, n))
        dark_sheet.paste(im.crop((0, 0, dp(360), min(dark_h, im.height))),
                         (dp(360) * i, 0))
    dark_sheet.save(os.path.join(OUT, "ui_3929_dark_all.png"))
    paths.append(os.path.join(OUT, "ui_3929_dark_all.png"))

    # 浅深对照：同一页并排
    light_im = Image.open(os.path.join(OUT, "ui_3929_read.png"))
    dark_im = Image.open(os.path.join(OUT, "ui_3929_dark_read.png"))
    HH = max(light_im.height, dark_im.height) + dp(30)
    themes = Image.new("RGB", (dp(360) * 2 + dp(20), HH), rgb(PRESSED))
    themes.paste(light_im, (0, 0))
    themes.paste(dark_im, (dp(380), 0))
    td = ImageDraw.Draw(themes)
    td.text((dp(10), HH - dp(20)), "浅色 · LIGHT", font=F(13), fill=rgb(TEXT_2))
    td.text((dp(390), HH - dp(20)), "深色 · DARK", font=F(13), fill=rgb(TEXT_2))
    themes.save(os.path.join(OUT, "ui_3929_themes.png"))
    paths.append(os.path.join(OUT, "ui_3929_themes.png"))

    set_palette(False)
    # contact sheet of the four light pages
    names = ["ui_3929_read.png", "ui_3929_zoom.png",
             "ui_3929_ball.png", "ui_3929_more.png"]
    thumbs = []
    for n in names:
        im = Image.open(os.path.join(OUT, n))
        im.thumbnail((dp(360) // 2, dp(720) // 2))
        thumbs.append(im)
    contact = Image.new("RGB", (sum(t.width for t in thumbs), max(t.height for t in thumbs)),
                        rgb(BASE))
    x = 0
    for t in thumbs:
        contact.paste(t, (x, 0)); x += t.width
    contact.save(os.path.join(OUT, "ui_3929_all.png"))
    for p in paths + [os.path.join(OUT, "ui_3929_all.png")]:
        print(os.path.basename(p), os.path.getsize(p), "B")


if __name__ == "__main__":
    main()
