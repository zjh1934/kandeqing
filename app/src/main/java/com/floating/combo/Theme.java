package com.floating.combo;

import android.graphics.drawable.GradientDrawable;

public final class Theme {

    public static final int MODE_SYSTEM = 0;
    public static final int MODE_DARK = 1;
    public static final int MODE_LIGHT = 2;
    public static final int MODE_DEFAULT = MODE_SYSTEM;

    public static int BASE = 0xFF121212;
    public static int RAISED = 0xFF1E1E1E;
    public static int OVERLAY = 0xFF262626;
    public static int PRESSED = 0xFF2C2C2C;
    public static int DIVIDER = 0xFF333333;
    public static int ACCENT = 0xFF1E7BFF;
    public static int ACCENT_SOFT = 0xFF2E2E2E;
    public static int ICON_BG = 0xFF22272F;
    public static int TRACK = 0xFF55606F;
    public static int SWITCH_EDGE = 0xFF7A8698;
    public static int BUTTON = 0xFF2C2C2C;
    public static int SUCCESS = 0xFF3ECF8E;
    public static int SUCCESS_SOFT = 0xFF12332A;
    public static int DANGER_SOFT = 0xFF3A1D20;
    public static int WARN = 0xFFF5A524;
    public static int DANGER = 0xFFF2545B;
    public static int TEXT = 0xFFF2F2F2;
    public static int TEXT_2 = 0xFFA8A8A8;
    public static int TEXT_3 = 0xFF777777;
    public static int GRADIENT_FROM = 0xFF1E7BFF;
    public static int GRADIENT_TO = 0xFF1E7BFF;

    public static final int TRANSPARENT = 0x00000000;
    public static final int SCRIM = 0x66000000;
    public static final int ON_ACCENT = 0xFFFFFFFF;
    public static final int QR_WHITE = 0xFFFFFFFF;

    public static int BG = 0xFF121212;
    public static int SURFACE = 0xFF1E1E1E;
    public static int SURFACE_2 = 0xFF262626;
    public static int BORDER = 0xFF333333;
    public static int TEAL = 0xFF1E7BFF;
    public static int BLUE = 0xFF1E7BFF;

    public static final int GRID = 4;
    public static final int GAP_GROUP = 18;
    public static final int CARD_PAD = 16;
    public static final int CARD_R = 20;
    public static final int TILE_R = 12;
    public static final int TILE = 40;
    public static final int TITLE_XL = 32;
    public static final int CTRL_R = 14;
    public static final int HIT = 48;
    public static final int ROW_SELECT = 56;
    public static final int ROW_SWITCH = 56;
    public static final int ROW_ACTION = 56;
    public static final int ROW_PLAIN = 52;
    public static final int ROW_SLIDER = 64;
    public static final int ROW_CHIPS = 64;
    public static final int ROW_BALL_PREVIEW = 96;
    public static final int ROW_SEGMENT = 52;
    public static final int ROW_PREVIEW = 60;
    public static final int ROW_RESET = 52;
    public static final int ROW_QR = 140;
    public static final int SWITCH_W = 48;
    public static final int SWITCH_H = 28;
    public static final int SWITCH_THUMB = 22;
    public static final int NAV_H = 62;
    public static final int FAB = 56;
    public static final int FAB_R = 28;

    public static final int DUR_MICRO = 120;
    public static final int DUR_STANDARD = 240;

    private Theme() {
    }

    public static void apply(int mode, boolean systemNight) {
        boolean dark = (mode == MODE_DARK)
                || (mode == MODE_SYSTEM && systemNight);
        if (dark) {
            BASE = 0xFF0E1116;
            RAISED = 0xFF171C24;
            OVERLAY = 0xFF1E2530;
            PRESSED = 0xFF232B36;
            DIVIDER = 0xFF262E3A;
            ACCENT = 0xFF5B8DFF;
            ACCENT_SOFT = 0xFF1B2A45;
            ICON_BG = 0xFF1D2531;
            TRACK = 0xFF55606F;
            SWITCH_EDGE = 0xFF7A8698;
            BUTTON = 0xFF1E2530;
            SUCCESS = 0xFF3ED9A0;
            SUCCESS_SOFT = 0xFF12332A;
            DANGER_SOFT = 0xFF3A1D20;
            WARN = 0xFFF5A524;
            DANGER = 0xFFF2545B;
            TEXT = 0xFFF2F5FA;
            TEXT_2 = 0xFF98A4B4;
            TEXT_3 = 0xFF6E7A8C;
            GRADIENT_FROM = 0xFF5B8DFF;
            GRADIENT_TO = 0xFF5B8DFF;
        } else {
            BASE = 0xFFF6F8FB;
            RAISED = 0xFFFFFFFF;
            OVERLAY = 0xFFF2F5FA;
            PRESSED = 0xFFE9EDF4;
            DIVIDER = 0xFFEDF0F5;
            ACCENT = 0xFF2F6BFF;
            ACCENT_SOFT = 0xFFE8F0FF;
            ICON_BG = 0xFFF1F5FB;
            TRACK = 0xFFB8C2D1;
            SWITCH_EDGE = 0xFF93A0B2;
            BUTTON = 0xFFF2F5FA;
            SUCCESS = 0xFF00B578;
            SUCCESS_SOFT = 0xFFE3F7EF;
            DANGER_SOFT = 0xFFFDEBEC;
            WARN = 0xFFD97706;
            DANGER = 0xFFDC2626;
            TEXT = 0xFF171B22;
            TEXT_2 = 0xFF8A93A0;
            TEXT_3 = 0xFFAEB6C2;
            GRADIENT_FROM = 0xFF2F6BFF;
            GRADIENT_TO = 0xFF2F6BFF;
        }
        BG = BASE;
        SURFACE = RAISED;
        SURFACE_2 = OVERLAY;
        BORDER = DIVIDER;
        TEAL = GRADIENT_FROM;
        BLUE = GRADIENT_TO;
    }

    public static GradientDrawable rounded(int color, float radiusPx,
                                           int strokeColor, float strokePx) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(radiusPx);
        if (strokePx > 0f) {
            g.setStroke((int) (strokePx + 0.5f), strokeColor);
        }
        return g;
    }

    public static GradientDrawable circle(int color, float radiusPx,
                                          int strokeColor, float strokePx) {
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL);
        g.setColor(color);
        g.setSize((int) (radiusPx * 2), (int) (radiusPx * 2));
        if (strokePx > 0f) {
            g.setStroke((int) (strokePx + 0.5f), strokeColor);
        }
        return g;
    }

    public static GradientDrawable brandGradient(float radiusPx) {
        GradientDrawable g = new GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                new int[]{GRADIENT_FROM, GRADIENT_TO});
        g.setCornerRadius(radiusPx);
        return g;
    }

    public static GradientDrawable brandGradientPill(float radiusPx) {
        return brandGradient(radiusPx);
    }

    public static GradientDrawable focusSurface(float radiusPx, float strokePx) {
        return rounded(RAISED, radiusPx, ACCENT, strokePx);
    }
}
