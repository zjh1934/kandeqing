package com.floating.combo;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Rect;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.GestureDetector;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.List;

public class MainActivity extends Activity
        implements TtsManager.OnInitListener {

    private Prefs prefs;

    private Ui.FabBall fabBall;
    private View tvConn;
    private TextView tvAccState;
    private LinearLayout accRow;
    private boolean syncSwitch = false;

    private ScrollView sv;
    private LinearLayout body;
    private LinearLayout navRow;
    private final LinearLayout[] pages = new LinearLayout[4];
    private final LinearLayout[] navItems = new LinearLayout[4];
    private int curTab = 0;
    private static int savedTab = 0;
    private GestureDetector swipeDetector;
    private boolean swipeArmed = true;
    private final int[] scrollPos = new int[4];
    private static final String[] NAV_LABELS = {"朗读", "放大", "悬浮球", "更多"};
    private static final int[] NAV_GLYPHS = {
            Ui.GlyphView.NAV_READ, Ui.GlyphView.NAV_ZOOM,
            Ui.GlyphView.NAV_ORB, Ui.GlyphView.NAV_MORE
    };

    private Ui.SelectRow spEngine, spVoice, spScope;
    private Button btnTry;
    private Runnable tryEnd;
    private boolean enginesLoaded = false;
    private List<TtsManager.Engine> engines = new ArrayList<TtsManager.Engine>();
    private List<TtsManager.Voice> voices = new ArrayList<TtsManager.Voice>();
    private String shownEngine = null;
    private String shownVoice = null;

    private ZoomPreview zoomPreview;
    private BallPreview ballPreview;
    private int colorIndex = 0;

    private LinearLayout logBody;
    private TextView tvLog;
    private boolean logOpen = false;
    private boolean logFull = false;

    private static final String WECHAT_ID = "Vssfsg";

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        prefs = new Prefs(this);
        colorIndex = prefs.colorIndex();
        Theme.apply(prefs.themeMode(), systemNight());
        setTheme(darkMode() ? R.style.AppThemeDark : R.style.AppTheme);

        Log.init(getApplicationContext());
        Haptics.init(getApplicationContext(), prefs.haptics());
        Log.i("ui", "主界面打开");

        setupWindow();

        LinearLayout screen = new LinearLayout(this);
        screen.setOrientation(LinearLayout.VERTICAL);
        screen.setBackgroundColor(Theme.BASE);

        sv = new ScrollView(this);
        sv.setBackgroundColor(Theme.BASE);
        sv.setFillViewport(true);
        screen.addView(sv, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f));

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        int p = Ui.dp(this, 20);
        root.setPadding(p, Ui.dp(this, 14), p, Ui.dp(this, 8));
        sv.addView(root);

        body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        root.addView(body);

        screen.addView(bottomNav());

        setupSwipe();

        pages[0] = pageRead();
        pages[1] = pageZoom();
        pages[2] = pageBall();
        pages[3] = pageMore();

        switchTab(savedTab, 0, false, true);
        setContentView(screen);

        TtsManager.setListener(this);
        TtsManager.init(getApplicationContext());
    }

    private void setupWindow() {
        Window win = getWindow();
        win.setBackgroundDrawable(new ColorDrawable(Theme.BASE));
        win.setStatusBarColor(Theme.BASE);
        win.setNavigationBarColor(Theme.BASE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            win.setNavigationBarDividerColor(Theme.DIVIDER);
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            View decor = win.getDecorView();
            int flags = decor.getSystemUiVisibility();
            boolean light = !darkMode();
            if (light) {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                }
            } else {
                flags &= ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    flags &= ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                }
            }
            decor.setSystemUiVisibility(flags);
        }
    }

    private boolean systemNight() {
        int m = getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK;
        return m == Configuration.UI_MODE_NIGHT_YES;
    }

    private boolean darkMode() {
        int m = prefs.themeMode();
        return m == Theme.MODE_DARK
                || (m == Theme.MODE_SYSTEM && systemNight());
    }

    @Override
    protected void onResume() {
        super.onResume();
        refreshStatus();
        if (fabBall != null) {
            fabBall.postDelayed(new Runnable() {
                @Override
                public void run() {
                    refreshStatus();
                }
            }, 1200);
        }
        if (!enginesLoaded) {
            enginesLoaded = true;
            reloadEngines();
        } else if (TtsManager.isReady()) {
            reloadVoices();
        }
    }

    @Override
    protected void onDestroy() {
        TtsManager.setListener(null);
        if (btnTry != null && tryEnd != null) {
            btnTry.removeCallbacks(tryEnd);
        }
        super.onDestroy();
    }

    private View ballStateRow() {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setMinimumHeight(Ui.dp(this, Theme.ROW_SELECT));
        int pad = Ui.dp(this, Theme.CARD_PAD);
        row.setPadding(pad, Ui.dp(this, 8), pad, Ui.dp(this, 8));

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        row.addView(texts, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        texts.addView(Ui.body(this, "悬浮球"));
        texts.addView(Ui.text(this, "两个独立小球 · 右下角红绿球一键开关",
                12, Theme.TEXT_2, false));
        texts.addView(Ui.text(this, "开关在右下角，不在这里重复摆",
                12, Theme.TEXT_3, false));

        LinearLayout badge = new LinearLayout(this);
        badge.setOrientation(LinearLayout.HORIZONTAL);
        badge.setGravity(Gravity.CENTER_VERTICAL);
        View d = new View(this);
        int ds = Ui.dp(this, 4);
        d.setBackgroundDrawable(Theme.circle(Theme.SUCCESS,
                Ui.dp(this, 4), 0, 0));
        badge.addView(d, new LinearLayout.LayoutParams(ds, ds));
        TextView ct = Ui.text(this, "已连接", 12, Theme.SUCCESS, true);
        ct.setPadding(Ui.dp(this, 6), 0, 0, 0);
        badge.addView(ct);
        row.addView(badge);
        tvConn = badge;
        return row;
    }

    private View accessRow() {
        accRow = new LinearLayout(this);
        accRow.setOrientation(LinearLayout.HORIZONTAL);
        accRow.setGravity(Gravity.CENTER_VERTICAL);
        accRow.setMinimumHeight(Ui.dp(this, 64));
        int pad = Ui.dp(this, Theme.CARD_PAD);
        accRow.setPadding(pad, Ui.dp(this, 8), pad, Ui.dp(this, 8));

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        accRow.addView(texts, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        texts.addView(Ui.body(this, "无障碍权限"));
        texts.addView(Ui.text(this, "按住放大、点字朗读都靠它",
                12, Theme.TEXT_2, false));

        tvAccState = Ui.text(this, "", 12, Theme.SUCCESS, true);
        tvAccState.setPadding(Ui.dp(this, 10), Ui.dp(this, 5),
                Ui.dp(this, 10), Ui.dp(this, 5));
        accRow.addView(tvAccState);
        accRow.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (!accOn() || !ComboService.isRunning()) {
                    openAccSettings();
                }
            }
        });
        return accRow;
    }

    private void setBallOn(boolean on) {
        if (syncSwitch) {
            return;
        }
        if (!on) {
            prefs.setBallOn(false);
            ComboService.refresh();
            postRefresh(fabBall, 250);
            return;
        }
        prefs.setBallOn(true);
        if (!accOn()) {
            Ui.toast(MainActivity.this,
                    "球要挂在无障碍服务上，先去把它打开", false);
            openAccSettings();
            postRefresh(fabBall, 250);
            return;
        }
        if (!ComboService.isRunning()) {
            Ui.toast(MainActivity.this,
                    "服务被系统停掉了，去无障碍里关一次再开", false);
            openAccSettings();
            postRefresh(fabBall, 250);
            return;
        }
        ComboService.refresh();
        postRefresh(fabBall, 350);
    }

    private void openAccSettings() {
        try {
            Intent i = new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(i);
        } catch (Exception e) {
            Ui.toast(this, "打不开设置页，请手动去 设置→无障碍 里开启", false);
        }
    }

    private void postRefresh(View v, int ms) {
        v.postDelayed(new Runnable() {
            @Override
            public void run() {
                refreshStatus();
            }
        }, ms);
    }

    private void refreshStatus() {
        boolean acc = accOn();
        boolean running = ComboService.isRunning();
        Log.i("ui", "状态刷新 设置=" + prefs.ballOn() + " 无障碍=" + acc
                + " 服务=" + running);

        syncSwitch = true;
        fabBall.setOn(acc && prefs.ballOn());
        syncSwitch = false;
        tvConn.setVisibility(acc && running ? View.VISIBLE : View.GONE);

        if (acc && running) {
            tvAccState.setText("✓ 已开启");
            tvAccState.setTextColor(Theme.SUCCESS);
            tvAccState.setBackgroundDrawable(Theme.rounded(
                    Theme.SUCCESS_SOFT, Ui.dp(this, 12), 0, 0));
        } else {
            tvAccState.setText(!acc ? "去开启" : "去重启");
            tvAccState.setTextColor(Theme.ACCENT);
            tvAccState.setBackgroundDrawable(Theme.rounded(
                    Theme.ACCENT_SOFT, Ui.dp(this, 12), 0, 0));
        }
    }

    private boolean accOn() {
        try {
            String s = Settings.Secure.getString(getContentResolver(),
                    Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES);
            if (s == null) {
                return false;
            }
            return s.contains(getPackageName());
        } catch (Exception e) {
            return false;
        }
    }

    private View bottomNav() {
        LinearLayout wrap = new LinearLayout(this);
        wrap.setOrientation(LinearLayout.HORIZONTAL);
        wrap.setGravity(Gravity.BOTTOM);
        wrap.setBackgroundColor(Theme.BASE);
        wrap.setPadding(Ui.dp(this, 20), Ui.dp(this, 8),
                Ui.dp(this, 20), Ui.dp(this, 16));

        navRow = new LinearLayout(this);
        navRow.setOrientation(LinearLayout.HORIZONTAL);
        navRow.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                Ui.dp(this, 24), Theme.DIVIDER, Ui.dp(this, 1)));
        navRow.setPadding(Ui.dp(this, 6), Ui.dp(this, 6),
                Ui.dp(this, 6), Ui.dp(this, 6));
        rebuildNav();
        LinearLayout.LayoutParams nlp = new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        nlp.rightMargin = Ui.dp(this, 12);
        wrap.addView(navRow, nlp);

        fabBall = new Ui.FabBall(this);
        fabBall.setContentDescription("悬浮球开关");
        fabBall.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                setBallOn(!prefs.ballOn());
                refreshStatus();
            }
        });
        wrap.addView(fabBall);
        return wrap;
    }

    private void rebuildNav() {
        navRow.removeAllViews();
        for (int i = 0; i < NAV_LABELS.length; i++) {
            final int idx = i;
            LinearLayout item = Ui.navItem(this, NAV_GLYPHS[i],
                    NAV_LABELS[i], i == curTab);
            item.setContentDescription(NAV_LABELS[i]);
            item.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    switchTab(idx);
                }
            });
            navItems[i] = item;
            navRow.addView(item, new LinearLayout.LayoutParams(
                    0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        }
    }

    private void switchTab(int idx) {
        switchTab(idx, 0, false, false);
    }

    private void switchTab(int idx, int dir, boolean fromSwipe) {
        switchTab(idx, dir, fromSwipe, false);
    }

    private void switchTab(int idx, int dir, boolean fromSwipe, boolean force) {
        if (idx < 0 || idx >= pages.length) {
            return;
        }
        if (!force && idx == curTab) {
            return;
        }
        scrollPos[curTab] = sv.getScrollY();
        curTab = idx;
        savedTab = idx;
        body.removeAllViews();
        body.addView(pages[idx]);
        rebuildNav();
        final int restore = scrollPos[idx];
        sv.post(new Runnable() {
            @Override
            public void run() {
                sv.scrollTo(0, restore);
            }
        });
        if (!force) {
            Haptics.tap();
            Log.i("ui", "切到 " + NAV_LABELS[idx]
                    + (fromSwipe ? "（滑动）" : "（点按）"));
        }
        if (!Ui.reduceMotion(this)) {
            body.setAlpha(0f);
            body.setTranslationX(dir * Ui.dp(this, 18));
            body.animate().alpha(1f).translationX(0f)
                    .setDuration(Theme.DUR_STANDARD).start();
        } else {
            body.setAlpha(1f);
            body.setTranslationX(0f);
        }
    }

    private void setupSwipe() {
        swipeDetector = new GestureDetector(this,
                new GestureDetector.SimpleOnGestureListener() {
                    @Override
                    public boolean onDown(MotionEvent e) {
                        return true;
                    }

                    @Override
                    public boolean onFling(MotionEvent e1, MotionEvent e2,
                                          float vx, float vy) {
                        if (e1 == null || e2 == null || !swipeArmed) {
                            return false;
                        }
                        if (Ui.SelectRow.isAnyOpen()) {
                            return false;
                        }
                        float dx = e2.getX() - e1.getX();
                        float dy = e2.getY() - e1.getY();
                        if (Math.abs(dx) < Ui.dp(MainActivity.this, 72)) {
                            return false;
                        }
                        if (Math.abs(vx) < 500
                                || Math.abs(vx) < Math.abs(vy) * 1.3f) {
                            return false;
                        }
                        int dir = dx < 0 ? 1 : -1;
                        int next = curTab + dir;
                        if (next < 0 || next >= pages.length) {
                            return false;
                        }
                        switchTab(next, dir, true);
                        return true;
                    }
                });
        sv.setOnTouchListener(new View.OnTouchListener() {
            @Override
            public boolean onTouch(View v, MotionEvent ev) {
                if (ev.getActionMasked() == MotionEvent.ACTION_DOWN) {
                    swipeArmed = !touchOnSeekBar(ev.getX(), ev.getY());
                }
                if (swipeArmed) {
                    swipeDetector.onTouchEvent(ev);
                }
                return false;
            }
        });
    }

    private boolean touchOnSeekBar(float x, float y) {
        int[] loc = new int[2];
        sv.getLocationOnScreen(loc);
        final int gx = (int) (loc[0] + x);
        final int gy = (int) (loc[1] + y);
        return seekBarAt(body, gx, gy);
    }

    private boolean seekBarAt(View v, int x, int y) {
        if (v instanceof android.widget.SeekBar) {
            Rect r = new Rect();
            return v.getGlobalVisibleRect(r) && r.contains(x, y);
        }
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) {
                if (seekBarAt(g.getChildAt(i), x, y)) {
                    return true;
                }
            }
        }
        return false;
    }

    private LinearLayout pageColumn() {
        LinearLayout p = new LinearLayout(this);
        p.setOrientation(LinearLayout.VERTICAL);
        return p;
    }

    private LinearLayout.LayoutParams groupLp() {
        return Ui.lp(this, 0, 0, 0, Theme.GAP_GROUP);
    }

    private LinearLayout pageRead() {
        LinearLayout page = pageColumn();
        spEngine = Ui.selectRow(this, "语音引擎");
        spVoice = Ui.selectRow(this, "音色");
        spScope = Ui.selectRow(this, "读多少");
        List<String> scopeLabels = new ArrayList<String>();
        for (String s : Prefs.READ_SCOPE_LABELS) {
            scopeLabels.add(s);
        }
        spScope.setItems(scopeLabels);
        spScope.setSelection(prefs.readScope());
        spScope.setOnSelected(new Ui.SelectRow.OnSelected() {
            @Override
            public void on(int pos) {
                prefs.setReadScope(pos);
            }
        });
        btnTry = Ui.primaryButton(this, "试听一句");
        page.addView(Ui.group(this, "声音",
                spEngine, spVoice, spScope, btnTry), groupLp());

        page.addView(Ui.group(this, "调节",
                Ui.sliderRow(this, "语速", 50, 300,
                        (int) (prefs.rate() * 100),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return String.format("%.2f", v / 100f);
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                prefs.setRate(v / 100f);
                            }
                        }),
                Ui.sliderRow(this, "音调", 50, 200,
                        (int) (prefs.pitch() * 100),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return String.format("%.2f", v / 100f);
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                prefs.setPitch(v / 100f);
                            }
                        })), groupLp());

        page.addView(Ui.group(this, "剪贴板",
                Ui.switchRow(this, "复制朗读", "打开后多一个绿球，复制完点它就能听",
                        prefs.clipRead(),
                        new OnToggle() {
                            @Override
                            public void on(boolean on) {
                                prefs.setClipRead(on);
                                ComboService.refresh();
                            }
                        }),
                Ui.switchRow(this, "复制后自动朗读", "检测到新内容自动念，受系统限制",
                        prefs.clipAutoRead(),
                        new OnToggle() {
                            @Override
                            public void on(boolean on) {
                                prefs.setClipAutoRead(on);
                            }
                        })), groupLp());

        TextView clipHint = Ui.caption(this,
                "复制后点绿球最稳 · 自动读受系统限制 · 不联网不记内容");
        clipHint.setPadding(Ui.dp(this, 6), Ui.dp(this, 8),
                Ui.dp(this, 6), Ui.dp(this, 8));
        page.addView(clipHint);

        btnTry.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (!TtsManager.isReady()) {
                    Ui.toast(MainActivity.this, "引擎还没准备好，等一两秒", false);
                    return;
                }
                ComboService.stopBallSpeaking();
                TtsManager.speak("这是一句试听，声音正常就可以用了",
                        prefs.rate(), prefs.pitch());
                btnTry.setEnabled(false);
                btnTry.setText("正在试听…");
                if (tryEnd != null) {
                    btnTry.removeCallbacks(tryEnd);
                }
                tryEnd = new Runnable() {
                    @Override
                    public void run() {
                        btnTry.setEnabled(true);
                        btnTry.setText("试听一句");
                    }
                };
                btnTry.postDelayed(tryEnd, 4000);
            }
        });
        return page;
    }

    private void reloadEngines() {
        List<TtsManager.Engine> real = TtsManager.enumerate(this);
        engines = new ArrayList<TtsManager.Engine>();
        engines.add(new TtsManager.Engine("跟随系统默认", ""));
        engines.addAll(real);

        List<String> names = new ArrayList<String>();
        int sel = 0;
        String saved = TtsManager.getSavedEngine(this);
        for (int i = 0; i < engines.size(); i++) {
            TtsManager.Engine e = engines.get(i);
            names.add(e.name);
            if (saved != null && saved.length() > 0 && saved.equals(e.pkg)) {
                sel = i;
            }
        }
        spEngine.setItems(names);
        spEngine.setSelection(Math.min(sel, names.size() - 1));
        shownEngine = engines.get(Math.min(sel, engines.size() - 1)).pkg;
        spEngine.setOnSelected(new Ui.SelectRow.OnSelected() {
            @Override
            public void on(int pos) {
                if (engines == null || pos >= engines.size()) {
                    return;
                }
                String pkg = engines.get(pos).pkg;
                if (pkg.equals(shownEngine)) {
                    return;
                }
                shownEngine = pkg;
                if (pkg.equals(TtsManager.getSavedEngine(MainActivity.this))) {
                    return;
                }
                TtsManager.saveEngine(MainActivity.this, pkg);
                TtsManager.rebind(getApplicationContext());
                Ui.toast(MainActivity.this,
                        pkg.length() == 0 ? "正在切回系统默认引擎…"
                                : "正在切换引擎…", true);
            }
        });
        reloadVoices();
    }

    private void reloadVoices() {
        voices = TtsManager.listVoicesZhFirst();
        List<String> labels = new ArrayList<String>();
        int sel = 0;
        String saved = TtsManager.getSavedVoice(this);
        for (int i = 0; i < voices.size(); i++) {
            TtsManager.Voice v = voices.get(i);
            labels.add(v.label);
            if (saved != null && saved.length() > 0 && saved.equals(v.name)) {
                sel = i;
            }
        }
        if (labels.isEmpty()) {
            labels.add("默认音色");
        }
        spVoice.setItems(labels);
        spVoice.setSelection(Math.min(sel, labels.size() - 1));
        shownVoice = (voices.isEmpty())
                ? null : voices.get(Math.min(sel, voices.size() - 1)).name;
        spVoice.setOnSelected(new Ui.SelectRow.OnSelected() {
            @Override
            public void on(int pos) {
                if (voices == null || voices.isEmpty()) {
                    reloadVoices();
                    Ui.toast(MainActivity.this, "引擎还在准备，稍后再选一次", false);
                    return;
                }
                if (pos >= voices.size()) {
                    return;
                }
                String name = voices.get(pos).name;
                if (name.equals(shownVoice)) {
                    boolean ok = TtsManager.applyVoice(name);
                    Ui.toast(MainActivity.this,
                            ok ? "已应用当前音色" : "这个音色当前引擎用不了", ok);
                    return;
                }
                shownVoice = name;
                TtsManager.saveVoice(MainActivity.this, name);
                boolean ok = TtsManager.applyVoice(name);
                Ui.toast(MainActivity.this,
                        ok ? "已切换音色" : "这个音色当前引擎用不了", ok);
            }
        });
    }

    @Override
    public void onEngineReady(boolean ready, boolean cnOk, String pkg) {
        runOnUiThread(new Runnable() {
            @Override
            public void run() {
                if (TtsManager.isFailed()) {
                    Ui.toast(MainActivity.this, "引擎初始化失败，换一个试试", false);
                }
                reloadVoices();
            }
        });
    }

    private LinearLayout pageZoom() {
        LinearLayout page = pageColumn();
        zoomPreview = new ZoomPreview(this);
        zoomPreview.apply(prefs.scale());
        page.addView(Ui.group(this, "实时预览",
                Ui.previewRow(this, zoomPreview)), groupLp());

        page.addView(Ui.group(this, "参数",
                Ui.sliderRow(this, "倍率", 15, 50,
                        (int) (prefs.scale() * 10),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return String.format("%.1f×", v / 10f);
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                float s = v / 10f;
                                prefs.setScale(s);
                                zoomPreview.apply(s);
                            }
                        }),
                Ui.sliderRow(this, "触发时长", 120, 600, prefs.holdMs(),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return v + "ms";
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                prefs.setHoldMs(v);
                            }
                        })), groupLp());

        page.addView(Ui.group(this, "行为",
                Ui.switchRow(this, "放大时悬浮球跟着变大",
                        !prefs.compensate(),
                        new OnToggle() {
                            @Override
                            public void on(boolean on) {
                                prefs.setCompensate(!on);
                                ComboService.refresh();
                            }
                        }),
                Ui.resetRow(this, new Runnable() {
                    @Override
                    public void run() {
                        prefs.setScale(2.5f);
                        prefs.setHoldMs(260);
                        prefs.setCompensate(true);
                        ComboService.refresh();
                        rebuild();
                        Ui.iconToast(MainActivity.this, "放大的设置已恢复默认");
                    }
                })), groupLp());
        return page;
    }

    private LinearLayout pageBall() {
        LinearLayout page = pageColumn();
        page.addView(Ui.group(this, "外观",
                Ui.sliderRow(this, "大小", 36, 88, prefs.sizeDp(),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return v + "dp";
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                prefs.setSizeDp(v);
                                ComboService.refresh();
                            }
                        }),
                Ui.sliderRow(this, "不透明度", 20, 100,
                        (int) (prefs.alpha() * 100),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return v + "%";
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                prefs.setAlpha(v / 100f);
                                ComboService.refresh();
                            }
                        }),
                Ui.sliderRow(this, "闲置时", 5, 100,
                        (int) (prefs.idleAlpha() * 100),
                        new Fmt() {
                            @Override
                            public String text(int v) {
                                return v + "%";
                            }
                        },
                        new OnValue() {
                            @Override
                            public void on(int v) {
                                prefs.setIdleAlpha(v / 100f);
                                ComboService.refresh();
                            }
                        })), groupLp());

        ballPreview = new BallPreview(this);
        ballPreview.setColor(prefs.color());
        page.addView(Ui.group(this, "颜色",
                Ui.ballPreviewRow(this, ballPreview),
                Ui.chipsRow(this, prefs, colorIndex, new Runnable() {
                    @Override
                    public void run() {
                        colorIndex = prefs.colorIndex();
                        if (ballPreview != null) {
                            ballPreview.setColor(prefs.color());
                        }
                        ComboService.refresh();
                    }
                })), groupLp());

        page.addView(Ui.group(this, "行为",
                Ui.switchRow(this, "松手后自动贴边", prefs.snapEdge(),
                        new OnToggle() {
                            @Override
                            public void on(boolean on) {
                                prefs.setSnapEdge(on);
                            }
                        }),
                Ui.switchRow(this, "震动反馈", prefs.haptics(),
                        new OnToggle() {
                            @Override
                            public void on(boolean on) {
                                prefs.setHaptics(on);
                                Haptics.setEnabled(on);
                                ComboService.refresh();
                            }
                        }),
                Ui.resetRow(this, new Runnable() {
                    @Override
                    public void run() {
                        prefs.setSizeDp(Prefs.DEF_SIZE_DP);
                        prefs.setAlpha(Prefs.DEF_ALPHA);
                        prefs.setIdleAlpha(Prefs.DEF_IDLE_ALPHA);
                        prefs.setSnapEdge(Prefs.DEF_SNAP_EDGE);
                        prefs.setColorIndex(Prefs.DEF_COLOR_INDEX);
                        colorIndex = Prefs.DEF_COLOR_INDEX;
                        ComboService.refresh();
                        rebuild();
                        Ui.iconToast(MainActivity.this, "球的设置已恢复默认");
                    }
                })), groupLp());
        return page;
    }

    private void shareToFriend() {
        final String url = getString(R.string.share_download_url);
        final String msg = "看得清 —— 手机上的字看不清？按住小球放大，"
                + "点一下屏幕上的字就念给你听。\n"
                + "不联网、不上传，给爸妈装一个。\n"
                + "下载：" + url;
        try {
            Intent i = new Intent(Intent.ACTION_SEND);
            i.setType("text/plain");
            i.putExtra(Intent.EXTRA_SUBJECT, "看得清 · 给长辈装一个");
            i.putExtra(Intent.EXTRA_TEXT, msg);
            startActivity(Intent.createChooser(i, "推荐给朋友"));
        } catch (Exception e) {
            try {
                ClipboardManager cm =
                        (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                cm.setPrimaryClip(ClipData.newPlainText("看得清下载", msg));
                Ui.toast(this, "分享没打开，内容已复制，粘贴给朋友就行", true);
            } catch (Exception e2) {
                Ui.toast(this, "分享失败，下载页：" + url, false);
            }
        }
    }

    private void copyWechat() {
        try {
            ClipboardManager cm =
                    (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            cm.setPrimaryClip(ClipData.newPlainText("微信号", WECHAT_ID));
            Haptics.tap();
            Ui.iconToast(this, "微信号已复制：" + WECHAT_ID);
        } catch (Exception e) {
            Ui.toast(this, "复制失败，手动记一下：" + WECHAT_ID, false);
        }
    }

    private LinearLayout pageMore() {
        LinearLayout page = pageColumn();

        page.addView(Ui.group(this, "设置",
                ballStateRow(),
                accessRow(),
                Ui.segmentRow(this, prefs.themeMode(), new OnValue() {
                    @Override
                    public void on(int v) {
                        prefs.setThemeMode(v);
                        Theme.apply(v, systemNight());
                        rebuild();
                    }
                })), groupLp());

        page.addView(Ui.group(this, "关于",
                Ui.plainRow(this, "看得清 3.9.27 · 零网络权限"),
                Ui.plainRow(this, "本地处理 · 不联网 · 不上传"),
                logSection()), groupLp());

        page.addView(Ui.group(this, "分享",
                Ui.actionRow(this, "一键推荐给家人朋友", Ui.GlyphView.SHARE,
                        new Runnable() {
                            @Override
                            public void run() {
                                shareToFriend();
                            }
                        }),
                Ui.actionRow(this, "复制微信号  " + WECHAT_ID,
                        Ui.GlyphView.COPY,
                        new Runnable() {
                            @Override
                            public void run() {
                                copyWechat();
                            }
                        })), groupLp());

        page.addView(Ui.group(this, "其他",
                Ui.plainRow(this, "左右滑动切换选项卡 · 切换时轻震动"),
                Ui.qrRow(this, R.drawable.wechat_qr, WECHAT_ID)), groupLp());
        return page;
    }

    private LinearLayout logSection() {
        LinearLayout wrap = new LinearLayout(this);
        wrap.setOrientation(LinearLayout.VERTICAL);
        wrap.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        wrap.addView(Ui.actionRow(this, "查看诊断日志", Ui.GlyphView.DOC,
                new Runnable() {
                    @Override
                    public void run() {
                        logOpen = !logOpen;
                        logBody.setVisibility(logOpen ? View.VISIBLE : View.GONE);
                        if (logOpen) {
                            refreshLog();
                        }
                    }
                }));

        logBody = new LinearLayout(this);
        logBody.setOrientation(LinearLayout.VERTICAL);
        logBody.setVisibility(View.GONE);
        logBody.setPadding(Ui.dp(this, 12), Ui.dp(this, 8),
                Ui.dp(this, 12), Ui.dp(this, 8));

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        Button bCopy = Ui.smallButton(this, "复制日志");
        bCopy.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                String t = Log.content();
                if (t.length() == 0) {
                    Ui.toast(MainActivity.this, "还没有产生日志", false);
                    return;
                }
                try {
                    ClipboardManager cm = (ClipboardManager)
                            getSystemService(Context.CLIPBOARD_SERVICE);
                    cm.setPrimaryClip(ClipData.newPlainText("看得清日志", t));
                    Haptics.tap();
                    Ui.iconToast(MainActivity.this, "日志已复制，可直接粘贴给我");
                } catch (Exception e) {
                    Ui.toast(MainActivity.this, "复制失败", false);
                }
            }
        });
        row.addView(bCopy, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        Button bExport = Ui.smallButton(this, "导出日志");
        bExport.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                String p = Log.export(MainActivity.this);
                Ui.toast(MainActivity.this,
                        p == null ? "导出失败，可能还没产生日志" : "已导出：" + p,
                        p != null);
            }
        });
        LinearLayout.LayoutParams ep = new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        ep.leftMargin = Ui.dp(this, 6);
        row.addView(bExport, ep);
        Button bRefresh = Ui.smallButton(this, "刷新");
        bRefresh.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                refreshLog();
            }
        });
        LinearLayout.LayoutParams rp = new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        rp.leftMargin = Ui.dp(this, 6);
        row.addView(bRefresh, rp);
        logBody.addView(row);

        tvLog = Ui.text(this, "", 11, Theme.TEXT_2, false);
        tvLog.setTypeface(Typeface.MONOSPACE);
        tvLog.setSingleLine(false);
        logBody.addView(tvLog, Ui.lp(this, 0, 8, 0, 8));

        LinearLayout row2 = new LinearLayout(this);
        row2.setOrientation(LinearLayout.HORIZONTAL);
        final Button bMore = Ui.smallButton(this, "显示全部");
        bMore.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                logFull = !logFull;
                bMore.setText(logFull ? "只看最近 8 条" : "显示全部");
                refreshLog();
            }
        });
        row2.addView(bMore, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        Button bClear = Ui.smallButton(this, "清空日志");
        bClear.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                Log.clear();
                refreshLog();
                Ui.iconToast(MainActivity.this, "已清空");
            }
        });
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        cp.leftMargin = Ui.dp(this, 6);
        row2.addView(bClear, cp);
        logBody.addView(row2);

        TextView hint = Ui.caption(this,
                "只记手势、状态、错误和字数，不记你读的内容。");
        logBody.addView(hint, Ui.lp(this, 0, 8, 0, 0));

        wrap.addView(logBody);
        return wrap;
    }

    private void refreshLog() {
        if (tvLog == null) {
            return;
        }
        ArrayList<String> lines = Log.recent();
        StringBuilder sb = new StringBuilder();
        if (lines.isEmpty()) {
            sb.append("（暂无日志）");
        } else {
            int show = Math.min(logFull ? Log.MAX_RENDER : 8, lines.size());
            for (int k = 0; k < show; k++) {
                sb.append(lines.get(lines.size() - 1 - k)).append("\n");
            }
        }
        tvLog.setText(sb.toString());
    }

    private void rebuild() {
        recreate();
    }
}
