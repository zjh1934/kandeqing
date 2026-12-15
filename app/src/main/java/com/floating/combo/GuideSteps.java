package com.floating.combo;

import android.app.Activity;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.View.OnClickListener;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

public final class GuideSteps extends FrameLayout {

    private static GuideSteps shown;

    private final Activity act;
    private LinearLayout list;
    private TextView tvStep;
    private Button btnGo;
    private int cur = 0;

    private GuideSteps(Activity a) {
        super(a);
        act = a;
        setBackgroundColor(Theme.SCRIM);
        setClickable(true);
        setOnClickListener(new OnClickListener() {
            @Override
            public void onClick(View v) {
                close();
            }
        });

        LinearLayout card = new LinearLayout(a);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                Ui.dp(a, 20), Theme.DIVIDER, Ui.dp(a, 1)));
        card.setClickable(true);
        int pad = Ui.dp(a, 18);
        card.setPadding(pad, pad, pad, Ui.dp(a, 14));

        LinearLayout head = new LinearLayout(a);
        head.setOrientation(LinearLayout.HORIZONTAL);
        head.setGravity(Gravity.CENTER_VERTICAL);
        TextView t = Ui.body(a, "按这几步开启");
        t.setTextSize(19);
        t.setTextColor(Theme.TEXT);
        head.addView(t, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        Button close = Ui.smallButton(a, "收起");
        close.setOnClickListener(new OnClickListener() {
            @Override
            public void onClick(View v) {
                close();
            }
        });
        head.addView(close);
        card.addView(head);

        TextView rom = Ui.text(a, RomOs.name(), 12, Theme.ACCENT, true);
        rom.setPadding(0, Ui.dp(a, 4), 0, Ui.dp(a, 8));
        card.addView(rom);

        tvStep = Ui.caption(a, "");
        tvStep.setTextColor(Theme.TEXT_2);
        card.addView(tvStep);

        list = new LinearLayout(a);
        list.setOrientation(LinearLayout.VERTICAL);
        ScrollView sv = new ScrollView(a);
        sv.addView(list);
        sv.setFillViewport(false);
        card.addView(sv, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        LinearLayout btns = new LinearLayout(a);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setPadding(0, Ui.dp(a, 12), 0, 0);
        btnGo = Ui.primaryButton(a, "去这一步");
        btnGo.setOnClickListener(new OnClickListener() {
            @Override
            public void onClick(View v) {
                go();
            }
        });
        btns.addView(btnGo, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        Button done = Ui.smallButton(a, "我开好了");
        done.setOnClickListener(new OnClickListener() {
            @Override
            public void onClick(View v) {
                onReturn(act);
            }
        });
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        dlp.leftMargin = Ui.dp(a, 10);
        btns.addView(done, dlp);
        card.addView(btns);

        FrameLayout.LayoutParams flp = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.BOTTOM);
        int m = Ui.dp(a, 12);
        flp.leftMargin = m;
        flp.rightMargin = m;
        flp.bottomMargin = m;
        addView(card, flp);
        render();
    }

    public static boolean isOpen() {
        return shown != null;
    }

    public static void open(Activity a) {
        if (shown != null) {
            return;
        }
        try {
            ViewGroup decor = (ViewGroup) a.getWindow().getDecorView();
            GuideSteps g = new GuideSteps(a);
            decor.addView(g, new ViewGroup.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT,
                    ViewGroup.LayoutParams.MATCH_PARENT));
            shown = g;
            Log.i("guide", "分步箭头引导已打开：" + RomOs.name());
        } catch (Throwable t) {
            Log.i("guide", "分步引导挂不上，降级为直接跳设置页");
            shown = null;
            PermissionIntents.gotoAccessibility(a);
        }
    }

    public static void onReturn(Activity a) {
        GuidePanel.hide(a);
        if (shown == null) {
            return;
        }
        if (PermissionIntents.accessibilityEnabled(a) && ComboService.isRunning()) {
            close();
            Ui.toast(a, "无障碍已开启，两个球可以用了", true);
            Log.i("guide", "分步引导完成，服务已运行");
            return;
        }
        RomOs.Step[] all = RomOs.steps();
        if (shown.cur < all.length - 1) {
            shown.cur++;
        }
        shown.render();
        Log.i("guide", "从设置页返回，引导推进到第 " + (shown.cur + 1) + " 步");
    }

    public static void close() {
        if (shown == null) {
            return;
        }
        try {
            ViewGroup parent = (ViewGroup) shown.getParent();
            if (parent != null) {
                parent.removeView(shown);
            }
        } catch (Throwable t) {
        }
        shown = null;
    }

    private void go() {
        RomOs.Step[] all = RomOs.steps();
        if (cur >= all.length) {
            return;
        }
        RomOs.Step s = all[cur];
        GuidePanel.show(act, s);
        boolean ok;
        if (RomOs.ACT_RESTRICTED.equals(s.action)) {
            ok = PermissionIntents.gotoRestrictedSettings(act);
        } else if (RomOs.ACT_BRAND_PERM.equals(s.action)) {
            ok = PermissionIntents.gotoBrandPermissionPage(act);
        } else {
            ok = PermissionIntents.gotoAccessibility(act);
        }
        if (!ok) {
            Ui.toast(act, "打不开设置页，请手动找一下", false);
        }
    }

    private void render() {
        RomOs.Step[] all = RomOs.steps();
        tvStep.setText("第 " + (cur + 1) + " / " + all.length + " 步"
                + " · 箭头指向要点的位置");
        list.removeAllViews();
        for (int i = 0; i < all.length; i++) {
            final RomOs.Step s = all[i];
            LinearLayout row = new LinearLayout(act);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setBackgroundDrawable(Theme.rounded(
                    i == cur ? Theme.ACCENT_SOFT : Theme.TRANSPARENT,
                    Ui.dp(act, 12), 0, 0));
            int p = Ui.dp(act, 10);
            row.setPadding(p, p, p, p);

            TextView num = Ui.text(act, String.valueOf(i + 1), 14,
                    i == cur ? Theme.ACCENT : Theme.TEXT_3, true);
            num.setGravity(Gravity.CENTER);
            num.setBackgroundDrawable(Theme.rounded(
                    i == cur ? Theme.ACCENT_SOFT : Theme.SURFACE_2,
                    Ui.dp(act, 12), 0, 0));
            row.addView(num, new LinearLayout.LayoutParams(
                    Ui.dp(act, 26), Ui.dp(act, 26)));

            LinearLayout texts = new LinearLayout(act);
            texts.setOrientation(LinearLayout.VERTICAL);
            TextView t1 = Ui.body(act, s.title);
            t1.setTextColor(Theme.TEXT);
            texts.addView(t1);
            TextView t2 = Ui.text(act, s.point, 12, Theme.TEXT_2, false);
            t2.setPadding(0, Ui.dp(act, 3), 0, 0);
            texts.addView(t2);
            row.addView(texts, new LinearLayout.LayoutParams(0,
                    LinearLayout.LayoutParams.WRAP_CONTENT, 1f));

            ArrowView arrow = new ArrowView(act, s.arrow);
            row.addView(arrow, new LinearLayout.LayoutParams(
                    Ui.dp(act, 46), Ui.dp(act, 46)));
            list.addView(row, new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT));
        }
        btnGo.setText(cur == 0 ? "去第 1 步" : "去第 " + (cur + 1) + " 步");
    }
}
