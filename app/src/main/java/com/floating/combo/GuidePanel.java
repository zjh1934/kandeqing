package com.floating.combo;

import android.content.Context;
import android.graphics.PixelFormat;
import android.os.Build;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

public final class GuidePanel {

    private static View shown;
    private static boolean trusted;

    private GuidePanel() {
    }

    public static boolean isShowing() {
        return shown != null;
    }

    public static void show(Context c, RomOs.Step s) {
        if (shown != null || s == null) {
            return;
        }
        final Context app = c.getApplicationContext();
        LinearLayout card = new LinearLayout(app);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                Ui.dp(app, 20), Theme.DIVIDER, Ui.dp(app, 1)));
        int pad = Ui.dp(app, 16);
        card.setPadding(pad, pad, pad, Ui.dp(app, 12));
        card.setElevation(Ui.dp(app, 6));

        TextView rom = Ui.text(app, RomOs.name(), 12, Theme.ACCENT, true);
        card.addView(rom);

        TextView title = Ui.body(app, s.title);
        title.setTextSize(18);
        title.setTextColor(Theme.TEXT);
        title.setPadding(0, Ui.dp(app, 6), 0, 0);
        card.addView(title);

        LinearLayout mid = new LinearLayout(app);
        mid.setOrientation(LinearLayout.HORIZONTAL);
        mid.setGravity(Gravity.CENTER_VERTICAL);
        TextView point = Ui.text(app, s.point, 14, Theme.TEXT_2, false);
        point.setLineSpacing(Ui.dp(app, 3), 1f);
        mid.addView(point, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        ArrowView arrow = new ArrowView(app, s.arrow);
        mid.addView(arrow, new LinearLayout.LayoutParams(
                Ui.dp(app, 56), Ui.dp(app, 56)));
        card.addView(mid);

        LinearLayout btns = new LinearLayout(app);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setPadding(0, Ui.dp(app, 8), 0, 0);
        Button again = Ui.primaryButton(app, "去这一步");
        again.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                PermissionIntents.gotoAccessibility(app);
            }
        });
        btns.addView(again, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        Button close = Ui.smallButton(app, "收起");
        close.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                hide(app);
            }
        });
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        clp.leftMargin = Ui.dp(app, 10);
        btns.addView(close, clp);
        card.addView(btns);

        int type = Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP_MR1
                ? WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY
                : WindowManager.LayoutParams.TYPE_PHONE;
        WindowManager.LayoutParams lp = new WindowManager.LayoutParams(
                WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.WRAP_CONTENT,
                type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                        | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
                PixelFormat.TRANSLUCENT);
        lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL;
        lp.y = Ui.dp(app, 40);

        boolean ok = false;
        if (ComboService.isRunning()) {
            ok = ComboService.addTrustedView(card, lp);
            trusted = ok;
        }
        if (!ok) {
            lp.type = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                    ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                    : WindowManager.LayoutParams.TYPE_PHONE;
            try {
                WindowManager wm = (WindowManager) app.getSystemService(Context.WINDOW_SERVICE);
                if (wm != null && PermissionIntents.canDrawOverlays(app)) {
                    wm.addView(card, lp);
                    ok = true;
                }
            } catch (Throwable t) {
            }
            trusted = false;
        }
        if (ok) {
            shown = card;
            Log.i("guide", trusted
                    ? "引导面板：无障碍可信悬浮层，可盖系统设置页"
                    : "引导面板：应用悬浮层，系统设置页会隐藏它，靠应用内箭头引导");
        } else {
            Log.i("guide", "引导面板加不上，降级为应用内分步箭头引导");
            shown = null;
        }
    }

    public static void hide(Context c) {
        if (shown == null) {
            return;
        }
        View v = shown;
        shown = null;
        if (trusted) {
            ComboService.removeTrustedView(v);
        } else {
            try {
                WindowManager wm = (WindowManager) c.getApplicationContext()
                        .getSystemService(Context.WINDOW_SERVICE);
                if (wm != null) {
                    wm.removeViewImmediate(v);
                }
            } catch (Throwable t) {
            }
        }
        trusted = false;
    }
}
