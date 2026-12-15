package com.floating.combo;

import android.content.Context;
import android.graphics.PixelFormat;
import android.os.Build;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

public final class GuidePanel {

    private static View shown;

    private GuidePanel() {
    }

    public static boolean isShowing() {
        return shown != null;
    }

    public static void show(Context c) {
        if (shown != null || !PermissionIntents.canDrawOverlays(c)) {
            return;
        }
        final Context app = c.getApplicationContext();
        final WindowManager wm = (WindowManager) app.getSystemService(Context.WINDOW_SERVICE);
        if (wm == null) {
            return;
        }

        LinearLayout card = new LinearLayout(app);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                Ui.dp(app, 20), Theme.DIVIDER, Ui.dp(app, 1)));
        int pad = Ui.dp(app, 18);
        card.setPadding(pad, pad, pad, Ui.dp(app, 14));
        card.setElevation(Ui.dp(app, 6));

        TextView title = Ui.body(app, "开启无障碍权限");
        title.setTextSize(19);
        title.setTextColor(Theme.TEXT);
        card.addView(title);

        TextView rom = Ui.text(app, RomOs.name(), 12, Theme.ACCENT, true);
        rom.setPadding(0, Ui.dp(app, 4), 0, Ui.dp(app, 10));
        card.addView(rom);

        TextView path = Ui.text(app, RomOs.accessibilityPath(), 16,
                Theme.TEXT, true);
        path.setLineSpacing(Ui.dp(app, 4), 1f);
        card.addView(path);

        TextView hint = Ui.text(app, RomOs.extraHint(), 13, Theme.TEXT_2, false);
        hint.setPadding(0, Ui.dp(app, 10), 0, Ui.dp(app, 4));
        hint.setLineSpacing(Ui.dp(app, 3), 1f);
        card.addView(hint);

        LinearLayout btns = new LinearLayout(app);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setPadding(0, Ui.dp(app, 10), 0, 0);
        Button go = Ui.primaryButton(app, "去开启");
        go.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                PermissionIntents.gotoAccessibility(app);
            }
        });
        btns.addView(go, new LinearLayout.LayoutParams(0,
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

        ScrollView scroll = new ScrollView(app);
        scroll.addView(card);
        scroll.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                Ui.dp(app, 20), Theme.DIVIDER, Ui.dp(app, 1)));

        int type = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                : WindowManager.LayoutParams.TYPE_PHONE;
        WindowManager.LayoutParams lp = new WindowManager.LayoutParams(
                WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.WRAP_CONTENT,
                type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                        | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
                PixelFormat.TRANSLUCENT);
        lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL;
        lp.x = 0;
        lp.y = Ui.dp(app, 40);
        lp.width = app.getResources().getDisplayMetrics().widthPixels
                - Ui.dp(app, 32);

        try {
            wm.addView(scroll, lp);
            shown = scroll;
            Log.i("guide", "悬浮引导面板已显示：" + RomOs.name());
        } catch (Throwable t) {
            Log.i("guide", "悬浮引导面板加不上，降级为纯文字提示");
            shown = null;
        }
    }

    public static void hide(Context c) {
        if (shown == null) {
            return;
        }
        try {
            Context app = c.getApplicationContext();
            WindowManager wm = (WindowManager) app.getSystemService(Context.WINDOW_SERVICE);
            if (wm != null) {
                wm.removeViewImmediate(shown);
            }
        } catch (Throwable t) {
        }
        shown = null;
    }
}
