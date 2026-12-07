package com.floating.combo;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.StateListDrawable;
import android.graphics.Paint;
import android.graphics.PorterDuff;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.provider.Settings;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.widget.Button;
import android.widget.CompoundButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.List;

public final class Ui {

    private Ui() {
    }

    public static int dp(Context c, int v) {
        return (int) (v * c.getResources().getDisplayMetrics().density + 0.5f);
    }

    public static int dp(Context c, float v) {
        return (int) (v * c.getResources().getDisplayMetrics().density + 0.5f);
    }

    public static boolean reduceMotion(Context c) {
        try {
            return Settings.Global.getFloat(c.getContentResolver(),
                    Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f;
        } catch (Exception e) {
            return false;
        }
    }

    public static void tnum(TextView t) {
        try {
            t.setFontFeatureSettings("tnum");
        } catch (Throwable ignored) {
        }
    }

    public static TextView text(Context c, String s, int sizeSp, int color, boolean bold) {
        TextView t = new TextView(c);
        t.setText(s);
        t.setTextSize(sizeSp);
        t.setTextColor(color);
        if (bold) {
            t.setTypeface(Typeface.DEFAULT_BOLD);
        }
        return t;
    }

    public static TextView body(Context c, String s) {
        return text(c, s, 16, Theme.TEXT, false);
    }

    public static TextView caption(Context c, String s) {
        return text(c, s, 12, Theme.TEXT_2, false);
    }

    public static TextView value(Context c, String s) {
        TextView t = text(c, s, 15, Theme.ACCENT, true);
        tnum(t);
        return t;
    }

    public static LinearLayout.LayoutParams lp(Context c, int l, int t, int r, int b) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        p.setMargins(dp(c, l), dp(c, t), dp(c, r), dp(c, b));
        return p;
    }

    private static LinearLayout.LayoutParams rowLp(Context c, int hDp) {
        return new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(c, hDp));
    }

    private static LinearLayout newRow(Context c, int hDp) {
        LinearLayout r = new LinearLayout(c);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));
        r.setMinimumHeight(dp(c, hDp));
        int p = dp(c, Theme.CARD_PAD);
        r.setPadding(p, dp(c, 8), p, dp(c, 8));
        return r;
    }

    public static LinearLayout group(Context c, String title, View... rows) {
        LinearLayout wrap = new LinearLayout(c);
        wrap.setOrientation(LinearLayout.VERTICAL);
        wrap.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        TextView h = text(c, title, 13, Theme.TEXT_2, true);
        LinearLayout.LayoutParams hlp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        hlp.leftMargin = dp(c, 6);
        hlp.topMargin = dp(c, 18);
        hlp.bottomMargin = dp(c, 8);
        wrap.addView(h, hlp);

        LinearLayout box = new LinearLayout(c);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                dp(c, Theme.CARD_R), 0, 0));
        for (int i = 0; i < rows.length; i++) {
            if (i > 0) {
                View line = new View(c);
                line.setBackgroundColor(Theme.DIVIDER);
                LinearLayout.LayoutParams llp = new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT,
                        Math.max(1, dp(c, 1)));
                llp.setMargins(dp(c, Theme.CARD_PAD), 0,
                        dp(c, Theme.CARD_PAD), 0);
                box.addView(line, llp);
            }
            box.addView(rows[i]);
        }
        wrap.addView(box);
        return wrap;
    }

    public static SelectRow selectRow(Context c, String label) {
        return new SelectRow(c, label);
    }

    public static final class SelectRow extends LinearLayout {

        public interface OnSelected {
            void on(int pos);
        }

        private final Context c;
        private final String labelText;
        private final LinearLayout row;
        private final TextView value;
        private final GlyphView chevron;
        private final List<String> items = new ArrayList<String>();
        private int selected = 0;
        private boolean expanded = false;
        private OnSelected cb;
        private android.widget.FrameLayout sheet;
        private LinearLayout sheetItems;
        private LinearLayout sheetCard;
        private android.widget.ScrollView sheetScroll;
        private android.graphics.drawable.ColorDrawable sheetScrim;
        private boolean sheetDismissing = false;

        private static java.lang.ref.WeakReference<SelectRow> sOpen;

        public static boolean isAnyOpen() {
            SelectRow r = sOpen == null ? null : sOpen.get();
            return r != null && r.expanded;
        }

        public SelectRow(Context c, String labelText) {
            super(c);
            this.c = c;
            this.labelText = labelText;
            setOrientation(LinearLayout.VERTICAL);
            setLayoutParams(new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT));

            row = new LinearLayout(c);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setLayoutParams(new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT));
            row.setMinimumHeight(dp(c, Theme.ROW_SELECT));
            row.setPadding(dp(c, Theme.CARD_PAD), dp(c, 6),
                    dp(c, Theme.CARD_PAD), dp(c, 6));

            TextView label = body(c, labelText);
            row.addView(label, new LinearLayout.LayoutParams(
                    0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));

            value = text(c, "", 15, Theme.ACCENT, true);
            value.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);
            value.setSingleLine(true);
            value.setEllipsize(android.text.TextUtils.TruncateAt.END);
            row.addView(value, new LinearLayout.LayoutParams(
                    0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));

            chevron = new GlyphView(c, GlyphView.CHEVRON);
            chevron.setBackgroundDrawable(null);
            chevron.setTint(Theme.TEXT_3);
            LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(
                    dp(c, 18), dp(c, 18));
            glp.leftMargin = dp(c, 8);
            row.addView(chevron, glp);

            row.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    toggle();
                }
            });
            addView(row);
        }

        public void setItems(List<String> list) {
            items.clear();
            if (list != null) {
                items.addAll(list);
            }
            if (selected >= items.size()) {
                selected = Math.max(0, items.size() - 1);
            }
            refreshValue();
            if (expanded) {
                rebuildSheet();
            }
        }

        public void setSelection(int pos) {
            selected = items.isEmpty() ? 0
                    : Math.max(0, Math.min(items.size() - 1, pos));
            refreshValue();
            if (expanded) {
                rebuildSheet();
            }
        }

        public void setOnSelected(OnSelected l) {
            cb = l;
        }

        private void refreshValue() {
            value.setText(items.isEmpty() ? "" : items.get(selected));
        }

        private void toggle() {
            if (!expanded && sOpen != null) {
                SelectRow prev = sOpen.get();
                if (prev != null && prev != this && prev.expanded) {
                    prev.setExpanded(false);
                }
            }
            setExpanded(!expanded);
        }

        private void setExpanded(boolean on) {
            expanded = on;
            chevron.setRotation(on ? 180f : 0f);
            if (on) {
                openSheet();
                sOpen = new java.lang.ref.WeakReference<SelectRow>(this);
            } else {
                closeSheet();
                if (sOpen != null && sOpen.get() == this) {
                    sOpen = null;
                }
            }
        }

        private void closeSheet() {
            if (sheet == null) {
                return;
            }
            View decor = decorView();
            if (decor instanceof android.view.ViewGroup) {
                ((android.view.ViewGroup) decor).removeView(sheet);
            }
            sheet = null;
            sheetItems = null;
            sheetCard = null;
            sheetScroll = null;
            sheetScrim = null;
            sheetDismissing = false;
        }

        private View decorView() {
            if (!(c instanceof android.app.Activity)) {
                return null;
            }
            return ((android.app.Activity) c).getWindow().getDecorView();
        }

        private void openSheet() {
            View decor = decorView();
            if (!(decor instanceof android.view.ViewGroup)) {
                return;
            }
            android.view.ViewGroup host = (android.view.ViewGroup) decor;
            closeSheet();

            sheet = new android.widget.FrameLayout(c);
            sheetScrim = new android.graphics.drawable.ColorDrawable(Theme.SCRIM);
            sheet.setBackgroundDrawable(sheetScrim);
            sheet.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    dismissSheet();
                }
            });

            // FluxSheetDetent.Wrap：卡片按内容量高度，不再写死 visible*56 把白卡拉满半屏。
            sheetCard = new LinearLayout(c);
            sheetCard.setOrientation(LinearLayout.VERTICAL);
            sheetCard.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                    dp(c, 22), 0, 0));
            sheetCard.setPadding(dp(c, 20), 0, dp(c, 20), dp(c, 18));
            sheetCard.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                }
            });
            android.widget.FrameLayout.LayoutParams clp =
                    new android.widget.FrameLayout.LayoutParams(
                            android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                            android.widget.FrameLayout.LayoutParams.WRAP_CONTENT,
                            Gravity.BOTTOM);

            // 可拖动区 = 24dp 把手容器 + 标题行（对齐 FluxSheet.kt 里 .draggable 的 Column）。
            LinearLayout dragRegion = new LinearLayout(c);
            dragRegion.setOrientation(LinearLayout.VERTICAL);

            android.widget.FrameLayout handleBox = new android.widget.FrameLayout(c);
            View handle = new View(c);
            handle.setBackgroundDrawable(Theme.rounded(Theme.DIVIDER,
                    dp(c, 2), 0, 0));
            android.widget.FrameLayout.LayoutParams hlp =
                    new android.widget.FrameLayout.LayoutParams(
                            dp(c, 38), dp(c, 4), Gravity.CENTER);
            handleBox.addView(handle, hlp);
            handleBox.setContentDescription("往下拖可收起面板");
            dragRegion.addView(handleBox, new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, dp(c, 24)));

            LinearLayout head = new LinearLayout(c);
            head.setOrientation(LinearLayout.HORIZONTAL);
            head.setGravity(Gravity.CENTER_VERTICAL);
            head.setPadding(0, dp(c, 4), 0, dp(c, 12));
            TextView title = text(c, labelText, 20, Theme.TEXT, true);
            head.addView(title, new LinearLayout.LayoutParams(
                    0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
            GlyphView close = new GlyphView(c, GlyphView.CLOSE);
            close.setBackgroundDrawable(Theme.circle(Theme.BUTTON,
                    dp(c, 16), 0, 0));
            close.setTint(Theme.TEXT_2);
            head.addView(close, new LinearLayout.LayoutParams(
                    dp(c, 32), dp(c, 32)));
            close.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    dismissSheet();
                }
            });
            dragRegion.addView(head);
            sheetCard.addView(dragRegion);
            attachSheetDrag(dragRegion);

            sheetItems = new LinearLayout(c);
            sheetItems.setOrientation(LinearLayout.VERTICAL);
            sheetScroll = new android.widget.ScrollView(c);
            sheetScroll.setVerticalScrollBarEnabled(false);
            sheetScroll.addView(sheetItems, new android.widget.FrameLayout.LayoutParams(
                    android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                    android.widget.FrameLayout.LayoutParams.WRAP_CONTENT));
            sheetCard.addView(sheetScroll, new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT));

            rebuildSheet();

            sheet.addView(sheetCard, clp);
            host.addView(sheet, new android.widget.FrameLayout.LayoutParams(
                    android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                    android.widget.FrameLayout.LayoutParams.MATCH_PARENT));
            Haptics.tap();   // 对应 FluxSheet.kt 的 haptics.gestureStart()
        }

        // 对应 FluxSheet.kt: rememberDraggableState / onDragStopped 的
        // dismissPx=90dp、flingPx=600dp/s、上拖 5 倍阻尼、未达阈值 animate(raw, 0f) 回弹。
        private void attachSheetDrag(View region) {
            region.setOnTouchListener(new View.OnTouchListener() {
                private float downY;
                private float prevY;
                private long prevT;
                private float velocity;
                private boolean dragging;

                @Override
                public boolean onTouch(View v, MotionEvent ev) {
                    if (sheetCard == null) {
                        return true;
                    }
                    switch (ev.getActionMasked()) {
                        case MotionEvent.ACTION_DOWN:
                            downY = ev.getRawY();
                            prevY = downY;
                            prevT = android.os.SystemClock.uptimeMillis();
                            velocity = 0f;
                            dragging = true;
                            sheetCard.animate().cancel();
                            return true;
                        case MotionEvent.ACTION_MOVE:
                            if (!dragging) {
                                return true;
                            }
                            float dy = ev.getRawY() - downY;
                            // 向下 1:1 跟手，向上 5 倍阻尼（源码 raw<0 时 /5）
                            sheetCard.setTranslationY(dy >= 0f ? dy : dy / 5f);
                            if (sheetScrim != null && dy > 0f
                                    && sheetCard.getHeight() > 0) {
                                float p = Math.min(1f, dy / sheetCard.getHeight());
                                sheetScrim.setAlpha((int) (102 * (1f - p)));
                            }
                            long now = android.os.SystemClock.uptimeMillis();
                            long dt = now - prevT;
                            if (dt > 0) {
                                velocity = (ev.getRawY() - prevY) * 1000f / dt;
                            }
                            prevY = ev.getRawY();
                            prevT = now;
                            return true;
                        case MotionEvent.ACTION_UP:
                        case MotionEvent.ACTION_CANCEL:
                            if (!dragging) {
                                return true;
                            }
                            dragging = false;
                            float total = ev.getRawY() - downY;
                            boolean far = total > dp(c, 90);
                            boolean fling = total > dp(c, 24)
                                    && velocity > dp(c, 600);
                            if (far || fling) {
                                dismissSheet();
                            } else {
                                if (sheetScrim != null) {
                                    sheetScrim.setAlpha(102);
                                }
                                sheetCard.animate().translationY(0f)
                                        .setDuration(Theme.DUR_STANDARD).start();
                            }
                            return true;
                        default:
                            return true;
                    }
                }
            });
        }

        private void dismissSheet() {
            if (sheetDismissing) {
                return;
            }
            sheetDismissing = true;
            Haptics.tap();   // 对应 FluxSheet.kt 的 haptics.gestureEnd()
            if (sheetCard == null || reduceMotion(c)) {
                setExpanded(false);
                return;
            }
            sheetCard.animate()
                    .translationY(dp(c, 360))
                    .alpha(0.7f)
                    .setDuration(Theme.DUR_STANDARD)
                    .withEndAction(new Runnable() {
                        @Override
                        public void run() {
                            setExpanded(false);
                        }
                    }).start();
        }

        private void rebuildSheet() {
            if (sheetItems == null) {
                return;
            }
            if (sheetScroll != null) {
                // Wrap：内容少就矮；只有长列表才封顶到屏高 60%（等价 maxH 约束）
                int maxH = (int) (c.getResources().getDisplayMetrics().heightPixels * 0.6f);
                int h = items.size() > 6
                        ? Math.min(dp(c, 6 * 52 + 8), maxH)
                        : LinearLayout.LayoutParams.WRAP_CONTENT;
                sheetScroll.setLayoutParams(new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT, h));
            }
            sheetItems.removeAllViews();
            for (int i = 0; i < items.size(); i++) {
                final int pos = i;
                final boolean on = (i == selected);
                LinearLayout item = new LinearLayout(c);
                item.setOrientation(LinearLayout.HORIZONTAL);
                item.setGravity(Gravity.CENTER_VERTICAL);
                item.setMinimumHeight(dp(c, 52));
                int pad = dp(c, 14);
                item.setPadding(pad, dp(c, 6), pad, dp(c, 6));
                if (on) {
                    item.setBackgroundDrawable(new android.graphics.drawable.InsetDrawable(
                            Theme.rounded(Theme.ACCENT_SOFT, dp(c, 14), 0, 0),
                            0, dp(c, 2), 0, dp(c, 2)));
                }
                TextView t = text(c, items.get(i), 16,
                        on ? Theme.ACCENT : Theme.TEXT, on);
                item.addView(t, new LinearLayout.LayoutParams(
                        0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
                if (on) {
                    GlyphView tick = new GlyphView(c, GlyphView.CHECK);
                    tick.setBackgroundDrawable(null);
                    tick.setTint(Theme.ACCENT);
                    item.addView(tick, new LinearLayout.LayoutParams(
                            dp(c, 22), dp(c, 22)));
                } else {
                    View ring = new View(c);
                    ring.setBackgroundDrawable(Theme.circle(Theme.TRANSPARENT,
                            dp(c, 9), Theme.DIVIDER, dp(c, 1.5f)));
                    item.addView(ring, new LinearLayout.LayoutParams(
                            dp(c, 22), dp(c, 22)));
                }
                item.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        int old = selected;
                        setExpanded(false);
                        setSelection(pos);
                        if (cb != null && pos != old) {
                            cb.on(pos);
                        }
                    }
                });
                sheetItems.addView(item, new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT,
                        LinearLayout.LayoutParams.WRAP_CONTENT));
            }
        }
    }

    public static LinearLayout sliderRow(Context c, String label,
                                         int min, int max, int cur,
                                         final Fmt fmt, final OnValue cb) {
        LinearLayout r = new LinearLayout(c);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));
        r.setMinimumHeight(dp(c, Theme.ROW_SLIDER));
        int p = dp(c, Theme.CARD_PAD);
        r.setPadding(p, dp(c, 8), p, dp(c, 8));

        LinearLayout stack = new LinearLayout(c);
        stack.setOrientation(LinearLayout.VERTICAL);
        r.addView(stack, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));

        LinearLayout head = new LinearLayout(c);
        head.setOrientation(LinearLayout.HORIZONTAL);
        head.addView(body(c, label), new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        final TextView val = value(c, fmt.text(cur));
        head.addView(val);
        stack.addView(head, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        SeekBar sb = new SeekBar(c);
        sb.setMax(max - min);
        sb.setProgress(Math.max(0, Math.min(max - min, cur - min)));
        try {
            sb.getProgressDrawable().setColorFilter(Theme.ACCENT, PorterDuff.Mode.SRC_IN);
            if (sb.getThumb() != null) {
                sb.getThumb().setColorFilter(Theme.ACCENT, PorterDuff.Mode.SRC_IN);
            }
        } catch (Exception ignored) {
        }
        sb.setMinimumHeight(dp(c, 32));
        sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar s, int prog, boolean fromUser) {
                int v = prog + min;
                val.setText(fmt.text(v));
                if (fromUser && cb != null) {
                    cb.on(v);
                }
            }

            @Override
            public void onStartTrackingTouch(SeekBar s) {
            }

            @Override
            public void onStopTrackingTouch(SeekBar s) {
            }
        });
        stack.addView(sb, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(c, 36)));
        return r;
    }

    public static Switch makeSwitch(Context c) {
        Switch sw = new Switch(c);
        sw.setShowText(false);
        sw.setTextOn("");
        sw.setTextOff("");
        sw.setMinHeight(dp(c, Theme.HIT));
        sw.setMinimumWidth(dp(c, Theme.SWITCH_W));
        sw.setSwitchMinWidth(dp(c, Theme.SWITCH_W));
        sw.setThumbTextPadding(dp(c, 4));
        sw.setSplitTrack(false);
        sw.setThumbTintList(null);
        sw.setTrackTintList(null);
        int w = dp(c, Theme.SWITCH_W);
        int h = dp(c, Theme.SWITCH_H);
        int t = dp(c, Theme.SWITCH_THUMB);
        int stroke = Math.max(1, dp(c, 1));
        GradientDrawable on = new GradientDrawable();
        on.setShape(GradientDrawable.RECTANGLE);
        on.setColor(Theme.ACCENT);
        on.setCornerRadius(h / 2f);
        on.setSize(w, h);
        on.setStroke(stroke, Theme.ACCENT);
        GradientDrawable off = new GradientDrawable();
        off.setShape(GradientDrawable.RECTANGLE);
        off.setColor(Theme.TRACK);
        off.setCornerRadius(h / 2f);
        off.setSize(w, h);
        off.setStroke(stroke, Theme.SWITCH_EDGE);
        StateListDrawable track = new StateListDrawable();
        track.addState(new int[]{android.R.attr.state_checked}, on);
        track.addState(new int[]{}, off);
        sw.setTrackDrawable(track);
        GradientDrawable thumb = new GradientDrawable();
        thumb.setShape(GradientDrawable.OVAL);
        thumb.setColor(Theme.ON_ACCENT);
        thumb.setSize(t, t);
        thumb.setStroke(stroke, Theme.SWITCH_EDGE);
        sw.setThumbDrawable(thumb);
        return sw;
    }

    public static LinearLayout switchRow(Context c, String label,
                                         boolean checked, final OnToggle cb) {
        return switchRow(c, label, null, checked, cb);
    }

    public static LinearLayout switchRow(Context c, String label, String sub,
                                         boolean checked, final OnToggle cb) {
        LinearLayout r = newRow(c, Theme.ROW_SWITCH);
        LinearLayout texts = new LinearLayout(c);
        texts.setOrientation(LinearLayout.VERTICAL);
        r.addView(texts, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        texts.addView(body(c, label));
        if (sub != null) {
            TextView st = caption(c, sub);
            st.setPadding(0, dp(c, 2), dp(c, 10), 0);
            texts.addView(st);
        }
        final Switch sw = makeSwitch(c);
        sw.setChecked(checked);
        sw.setContentDescription(label);
        sw.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton b, boolean on) {
                if (cb != null) {
                    cb.on(on);
                }
            }
        });
        r.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                sw.toggle();
            }
        });
        r.addView(sw);
        return r;
    }

    public static LinearLayout actionRow(Context c, String label, int glyph,
                                         final Runnable onClick) {
        LinearLayout r = newRow(c, Theme.ROW_ACTION);
        GlyphView icon = new GlyphView(c, glyph);
        icon.setBackgroundDrawable(null);
        icon.setTint(Theme.ACCENT);
        LinearLayout.LayoutParams ilp = new LinearLayout.LayoutParams(
                dp(c, 20), dp(c, 20));
        ilp.rightMargin = dp(c, 12);
        r.addView(icon, ilp);
        TextView t = text(c, label, 15, Theme.ACCENT, false);
        r.addView(t, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        r.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (onClick != null) {
                    onClick.run();
                }
            }
        });
        return r;
    }

    public static LinearLayout resetRow(Context c, final Runnable onClick) {
        return actionRow(c, "恢复默认", GlyphView.RESET, onClick);
    }

    public static LinearLayout plainRow(Context c, String label) {
        LinearLayout r = newRow(c, Theme.ROW_PLAIN);
        TextView t = text(c, label, 14, Theme.TEXT_2, false);
        r.addView(t, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        return r;
    }

    public static LinearLayout chipsRow(Context c, final Prefs prefs,
                                        int selected, final Runnable onChange) {
        LinearLayout outer = new LinearLayout(c);
        outer.setOrientation(LinearLayout.HORIZONTAL);
        outer.setGravity(Gravity.CENTER_VERTICAL);
        outer.setLayoutParams(rowLp(c, Theme.ROW_CHIPS));
        int p = dp(c, 8);
        outer.setPadding(p, 0, p, 0);

        final LinearLayout row = new LinearLayout(c);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        buildChips(c, row, prefs, selected, onChange);
        android.widget.HorizontalScrollView hs =
                new android.widget.HorizontalScrollView(c);
        hs.setHorizontalScrollBarEnabled(false);
        hs.addView(row);
        outer.addView(hs, new LinearLayout.LayoutParams(
                0, LinearLayout.LayoutParams.MATCH_PARENT, 1f));
        return outer;
    }

    public static LinearLayout ballPreviewRow(Context c, BallPreview preview) {
        LinearLayout r = newRow(c, Theme.ROW_BALL_PREVIEW);
        LinearLayout box = new LinearLayout(c);
        box.setBackgroundDrawable(Theme.rounded(Theme.OVERLAY,
                dp(c, Theme.CTRL_R), 0, 0));
        box.addView(preview, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.MATCH_PARENT));
        r.addView(box, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(c, Theme.ROW_BALL_PREVIEW - 16)));
        return r;
    }

    public static void buildChips(final Context c, LinearLayout row,
                                  final Prefs prefs, final int selected,
                                  final Runnable onChange) {
        row.removeAllViews();
        for (int i = 0; i < Prefs.COLORS.length; i++) {
            final int idx = i;
            boolean sel = (i == selected);
            LinearLayout chip = new LinearLayout(c);
            chip.setOrientation(LinearLayout.VERTICAL);
            chip.setGravity(Gravity.CENTER_HORIZONTAL);
            chip.setMinimumHeight(dp(c, Theme.HIT));
            chip.setPadding(dp(c, 6), dp(c, 4), dp(c, 6), dp(c, 2));
            chip.setContentDescription(Prefs.COLOR_NAMES[i]
                    + (sel ? "，已选中" : ""));

            BallChipView ball = new BallChipView(c);
            ball.setColor(Prefs.COLORS[i]);
            ball.setChecked(sel);
            chip.addView(ball, new LinearLayout.LayoutParams(
                    dp(c, 38), dp(c, 38)));

            TextView n = text(c, Prefs.COLOR_NAMES[i], 11,
                    sel ? Theme.ACCENT : Theme.TEXT_2, sel);
            n.setPadding(0, dp(c, 2), 0, 0);
            chip.addView(n);

            chip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    prefs.setColorIndex(idx);
                    buildChips(c, row, prefs, idx, onChange);
                    if (onChange != null) {
                        onChange.run();
                    }
                }
            });
            row.addView(chip);
        }
    }

    public static LinearLayout segmentRow(Context c, int selected,
                                          final OnValue cb) {
        LinearLayout r = newRow(c, Theme.ROW_SEGMENT);
        String[] items = new String[]{"跟随系统", "深色", "浅色"};
        LinearLayout box = new LinearLayout(c);
        box.setOrientation(LinearLayout.HORIZONTAL);
        box.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(c, 36)));
        for (int i = 0; i < items.length; i++) {
            final int idx = i;
            boolean on = (i == selected);
            TextView seg = text(c, items[i], 12,
                    on ? Theme.ACCENT : Theme.TEXT_2, on);
            seg.setGravity(Gravity.CENTER);
            seg.setBackgroundDrawable(Theme.rounded(
                    on ? Theme.ACCENT_SOFT : Theme.OVERLAY,
                    dp(c, Theme.CTRL_R), 0, 0));
            LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(
                    0, LinearLayout.LayoutParams.MATCH_PARENT, 1f);
            if (i > 0) {
                slp.leftMargin = dp(c, 4);
            }
            seg.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (cb != null) {
                        cb.on(idx);
                    }
                }
            });
            box.addView(seg, slp);
        }
        r.addView(box, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(c, 36)));
        return r;
    }

    public static LinearLayout previewRow(Context c, View preview) {
        LinearLayout r = newRow(c, Theme.ROW_PREVIEW);
        LinearLayout box = new LinearLayout(c);
        box.setOrientation(LinearLayout.HORIZONTAL);
        box.setGravity(Gravity.CENTER_VERTICAL);
        box.setBackgroundDrawable(Theme.rounded(Theme.OVERLAY,
                dp(c, Theme.CTRL_R), 0, 0));
        box.addView(preview, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(c, Theme.ROW_PREVIEW - 16)));
        r.addView(box, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(c, Theme.ROW_PREVIEW - 16)));
        return r;
    }

    public static LinearLayout qrRow(Context c, int qrResId, String wxId) {
        LinearLayout r = new LinearLayout(c);
        r.setOrientation(LinearLayout.VERTICAL);
        r.setGravity(Gravity.CENTER_HORIZONTAL);
        r.setLayoutParams(rowLp(c, Theme.ROW_QR));
        r.setPadding(0, dp(c, 8), 0, dp(c, 6));

        int size = dp(c, 96);
        LinearLayout holder = new LinearLayout(c);
        holder.setOrientation(LinearLayout.VERTICAL);
        holder.setBackgroundDrawable(Theme.rounded(Theme.QR_WHITE,
                dp(c, 12), 0, 0));
        holder.setPadding(dp(c, 8), dp(c, 8), dp(c, 8), dp(c, 8));
        holder.setGravity(Gravity.CENTER_HORIZONTAL);
        ImageView qr = new ImageView(c);
        qr.setImageResource(qrResId);
        qr.setScaleType(ImageView.ScaleType.FIT_CENTER);
        qr.setContentDescription("作者的微信二维码");
        holder.addView(qr, new LinearLayout.LayoutParams(size, size));
        r.addView(holder, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        TextView id = text(c, "微信号  " + wxId, 13, Theme.TEXT, true);
        id.setGravity(Gravity.CENTER);
        id.setPadding(0, dp(c, 12), 0, 0);
        r.addView(id);
        return r;
    }

    public static Button primaryButton(Context c, String label) {
        Button b = new Button(c);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextSize(16);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setTextColor(Theme.ON_ACCENT);
        b.setBackgroundDrawable(Theme.rounded(Theme.ACCENT,
                dp(c, 26), 0, 0));
        b.setMinimumHeight(dp(c, 52));
        return b;
    }

    public static Button smallButton(Context c, String label) {
        Button b = new Button(c);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextSize(14);
        b.setTextColor(Theme.TEXT);
        b.setBackgroundDrawable(Theme.rounded(Theme.RAISED,
                dp(c, 26), Theme.DIVIDER, dp(c, 1)));
        b.setMinimumHeight(dp(c, 42));
        b.setPadding(dp(c, 14), 0, dp(c, 14), 0);
        return b;
    }

    public static void toast(Context c, String msg, boolean ok) {
        try {
            TextView t = text(c, (ok ? "✓  " : "!  ") + msg,
                    13, Theme.TEXT, false);
            int h = dp(c, 14);
            t.setPadding(h, dp(c, 9), h, dp(c, 9));
            t.setBackgroundDrawable(Theme.rounded(Theme.OVERLAY,
                    dp(c, 12), 0, 0));
            Toast toast = new Toast(c);
            toast.setView(t);
            toast.setDuration(Toast.LENGTH_SHORT);
            toast.setGravity(Gravity.BOTTOM, 0, dp(c, 72));
            toast.show();
        } catch (Exception ignored) {
        }
    }

    public static void iconToast(Context c, String msg) {
        toast(c, msg, true);
    }

    public static LinearLayout navItem(Context c, int glyph, String label,
                                       boolean active) {
        LinearLayout v = new LinearLayout(c);
        v.setOrientation(LinearLayout.VERTICAL);
        v.setGravity(Gravity.CENTER);
        v.setBackgroundDrawable(Theme.rounded(
                active ? Theme.ACCENT_SOFT : Theme.TRANSPARENT,
                dp(c, 18), 0, 0));
        v.setPadding(dp(c, 8), dp(c, 8), dp(c, 8), dp(c, 8));
        GlyphView g = new GlyphView(c, glyph);
        g.setBackgroundDrawable(null);
        g.setTint(active ? Theme.ACCENT : Theme.TEXT_2);
        v.addView(g, new LinearLayout.LayoutParams(dp(c, 22), dp(c, 22)));
        TextView l = text(c, label, 12,
                active ? Theme.ACCENT : Theme.TEXT_2, active);
        l.setGravity(Gravity.CENTER);
        v.addView(l);
        v.setMinimumHeight(dp(c, 52));
        return v;
    }

    public static final class FabBall extends View {

        private boolean on = true;
        private final Paint body = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint halo = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint rim = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint word = new Paint(Paint.ANTI_ALIAS_FLAG);

        public FabBall(Context c) {
            super(c);
            setLayoutParams(new LinearLayout.LayoutParams(
                    dp(c, Theme.FAB), dp(c, Theme.FAB)));
            setElevation(dp(c, 4));
            word.setColor(Theme.ON_ACCENT);
            word.setTypeface(Typeface.DEFAULT_BOLD);
            word.setTextSize(dp(c, 21));
            word.setTextAlign(Paint.Align.CENTER);
            rim.setStyle(Paint.Style.STROKE);
            rim.setStrokeWidth(dp(c, 1.5f));
            setOn(true);
        }

        private static int shade(int argb, float f) {
            int r = (argb >> 16) & 255;
            int g = (argb >> 8) & 255;
            int b = argb & 255;
            r = Math.min(255, (int) (r + (255 - r) * f));
            g = Math.min(255, (int) (g + (255 - g) * f));
            b = Math.min(255, (int) (b + (255 - b) * f));
            return (argb & 0xFF000000) | (r << 16) | (g << 8) | b;
        }

        private static int withAlpha(int argb, int a) {
            return (argb & 0x00FFFFFF) | (a << 24);
        }

        public void setOn(boolean v) {
            on = v;
            setContentDescription(v ? "悬浮球已开启，点一下关闭"
                    : "悬浮球已关闭，点一下开启");
            invalidate();
        }

        public boolean isOn() {
            return on;
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            float cx = getWidth() / 2f;
            float cy = getHeight() / 2f;
            float r = Math.min(cx, cy) - dp(getContext(), 3);
            int base = on ? Theme.SUCCESS : Theme.DANGER;

            halo.setShader(new android.graphics.RadialGradient(
                    cx, cy, r * 1.30f,
                    new int[]{withAlpha(base, 0x55), withAlpha(base, 0)},
                    new float[]{0.62f, 1f},
                    android.graphics.Shader.TileMode.CLAMP));
            canvas.drawCircle(cx, cy, r * 1.30f, halo);

            body.setShader(new android.graphics.RadialGradient(
                    cx - r * 0.32f, cy - r * 0.38f, r * 1.55f,
                    new int[]{shade(base, 0.42f), base},
                    new float[]{0f, 1f},
                    android.graphics.Shader.TileMode.CLAMP));
            canvas.drawCircle(cx, cy, r, body);

            rim.setColor(withAlpha(0xFFFFFFFF, 0x66));
            canvas.drawCircle(cx, cy, r - dp(getContext(), 0.75f), rim);

            Paint.FontMetrics fm = word.getFontMetrics();
            float baseline = cy - (fm.ascent + fm.descent) / 2f;
            canvas.drawText(on ? "开" : "关", cx, baseline, word);
        }
    }

    public static final class GlyphView extends View {
        public static final int SHARE = 1;
        public static final int COPY = 2;
        public static final int RESET = 3;
        public static final int NAV_READ = 4;
        public static final int NAV_ZOOM = 5;
        public static final int NAV_ORB = 6;
        public static final int NAV_MORE = 7;
        public static final int CHEVRON = 8;
        public static final int CHECK = 9;
        public static final int SPEAKER = 10;
        public static final int SLIDER = 11;
        public static final int CLIP = 12;
        public static final int PALETTE = 13;
        public static final int SETTINGS = 14;
        public static final int DOC = 15;
        public static final int SHIELD = 16;
        public static final int SEARCH = 17;
        public static final int POWER = 18;
        public static final int LINK = 19;
        public static final int BELL = 20;
        public static final int PLUS = 21;
        public static final int CLOSE = 22;

        private final int kind;
        private final Paint paint;
        private int tint = 0;

        public GlyphView(Context c, int kind) {
            super(c);
            this.kind = kind;
            paint = new Paint(Paint.ANTI_ALIAS_FLAG);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(Ui.dp(c, 1.4f));
            paint.setStrokeCap(Paint.Cap.ROUND);
            if (kind <= RESET) {
                setBackgroundDrawable(Theme.rounded(Theme.BUTTON,
                        Ui.dp(c, 14), 0, 0));
            }
        }

        public void setTint(int color) {
            tint = color;
            invalidate();
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            paint.setColor(tint != 0 ? tint : Theme.ACCENT);
            float cx = getWidth() / 2f;
            float cy = getHeight() / 2f;
            float r = getWidth() * 0.30f;
            Paint fill = new Paint(paint);
            fill.setStyle(Paint.Style.FILL);

            if (kind == RESET) {
                RectF box = new RectF(cx - r, cy - r, cx + r, cy + r);
                canvas.drawArc(box, 35f, 290f, false, paint);
                double a = Math.toRadians(35);
                float px = (float) (cx + r * Math.cos(a));
                float py = (float) (cy + r * Math.sin(a));
                canvas.drawCircle(px, py, Ui.dp(getContext(), 1.6f), fill);
            } else if (kind == SHARE) {
                canvas.drawLine(cx - r, cy + r * 0.7f, cx + r, cy - r * 0.7f, paint);
                float ax = cx + r * 0.35f;
                float ay = cy - r * 0.9f;
                android.graphics.Path p = new android.graphics.Path();
                p.moveTo(ax, ay - r * 0.45f);
                p.lineTo(ax + r * 0.7f, ay);
                p.lineTo(ax + r * 0.15f, ay + r * 0.55f);
                p.close();
                canvas.drawPath(p, fill);
            } else if (kind == COPY) {
                float s = r * 0.85f;
                RectF a = new RectF(cx - s, cy - s, cx + s * 0.25f, cy + s * 0.25f);
                RectF b = new RectF(cx - s * 0.25f, cy - s * 0.25f, cx + s, cy + s);
                canvas.drawRoundRect(a, Ui.dp(getContext(), 2), Ui.dp(getContext(), 2), paint);
                canvas.drawRoundRect(b, Ui.dp(getContext(), 2), Ui.dp(getContext(), 2), paint);
            } else if (kind == NAV_READ) {
                float[] hs = new float[]{r * 0.9f, r * 1.8f, r * 1.3f};
                for (int k = 0; k < 3; k++) {
                    float x = cx - r + k * r;
                    canvas.drawRect(x - Ui.dp(getContext(), 1), cy - hs[k] / 2,
                            x + Ui.dp(getContext(), 1), cy + hs[k] / 2, fill);
                }
            } else if (kind == NAV_ZOOM) {
                canvas.drawCircle(cx - r * 0.25f, cy - r * 0.25f, r * 0.8f, paint);
                canvas.drawLine(cx + r * 0.3f, cy + r * 0.3f,
                        cx + r * 1.05f, cy + r * 1.05f, paint);
            } else if (kind == NAV_ORB) {
                canvas.drawCircle(cx, cy, r * 1.05f, paint);
                canvas.drawCircle(cx, cy, r * 0.38f, fill);
            } else if (kind == CHEVRON) {
                float a = getWidth() * 0.24f;
                canvas.drawLine(cx - a, cy - a * 0.45f, cx, cy + a * 0.45f, paint);
                canvas.drawLine(cx, cy + a * 0.45f, cx + a, cy - a * 0.45f, paint);
            } else if (kind == CHECK) {
                canvas.drawLine(cx - r * 0.8f, cy, cx - r * 0.1f, cy + r * 0.6f, paint);
                canvas.drawLine(cx - r * 0.1f, cy + r * 0.6f,
                        cx + r * 0.9f, cy - r * 0.65f, paint);
            } else if (kind == SPEAKER) {
                float s = r * 0.85f;
                canvas.drawRect(cx - s * 1.1f, cy - s * 0.38f,
                        cx - s * 0.42f, cy + s * 0.38f, fill);
                android.graphics.Path p = new android.graphics.Path();
                p.moveTo(cx - s * 0.42f, cy - s * 0.38f);
                p.lineTo(cx + s * 0.18f, cy - s * 1.0f);
                p.lineTo(cx + s * 0.18f, cy + s * 1.0f);
                p.lineTo(cx - s * 0.42f, cy + s * 0.38f);
                p.close();
                canvas.drawPath(p, fill);
                canvas.drawArc(new RectF(cx + s * 0.05f, cy - s * 0.7f,
                        cx + s * 0.95f, cy + s * 0.7f), -65f, 130f, false, paint);
            } else if (kind == SLIDER) {
                canvas.drawLine(cx - r, cy - r * 0.5f, cx + r, cy - r * 0.5f, paint);
                canvas.drawLine(cx - r, cy + r * 0.5f, cx + r, cy + r * 0.5f, paint);
                canvas.drawCircle(cx - r * 0.35f, cy - r * 0.5f, r * 0.24f, fill);
                canvas.drawCircle(cx + r * 0.45f, cy + r * 0.5f, r * 0.24f, fill);
            } else if (kind == CLIP) {
                float s = r * 0.85f;
                canvas.drawRoundRect(new RectF(cx - s, cy - s * 0.85f,
                                cx + s, cy + s),
                        Ui.dp(getContext(), 2), Ui.dp(getContext(), 2), paint);
                canvas.drawRect(cx - s * 0.42f, cy - s * 1.12f,
                        cx + s * 0.42f, cy - s * 0.7f, fill);
                canvas.drawLine(cx - s * 0.5f, cy, cx + s * 0.5f, cy, paint);
                canvas.drawLine(cx - s * 0.5f, cy + s * 0.42f,
                        cx + s * 0.15f, cy + s * 0.42f, paint);
            } else if (kind == PALETTE) {
                canvas.drawCircle(cx, cy, r, paint);
                canvas.drawCircle(cx - r * 0.4f, cy - r * 0.35f, r * 0.18f, fill);
                canvas.drawCircle(cx + r * 0.38f, cy - r * 0.3f, r * 0.18f, fill);
                canvas.drawCircle(cx, cy + r * 0.42f, r * 0.18f, fill);
            } else if (kind == SETTINGS) {
                float outer = r * 1.02f;
                float inner = r * 0.70f;
                android.graphics.Path gear = new android.graphics.Path();
                for (int i = 0; i < 8; i++) {
                    double a = Math.toRadians(i * 45 - 90);
                    double[] deg = new double[]{-17, -11, 11, 17};
                    float[] rad = new float[]{inner, outer, outer, inner};
                    for (int j = 0; j < 4; j++) {
                        double t = Math.toRadians(deg[j]) + a;
                        float gx = cx + (float) (Math.cos(t) * rad[j]);
                        float gy = cy + (float) (Math.sin(t) * rad[j]);
                        if (i == 0 && j == 0) {
                            gear.moveTo(gx, gy);
                        } else {
                            gear.lineTo(gx, gy);
                        }
                    }
                }
                gear.close();
                canvas.drawPath(gear, paint);
                canvas.drawCircle(cx, cy, r * 0.32f, paint);
            } else if (kind == DOC) {
                float s = r * 0.9f;
                canvas.drawRoundRect(new RectF(cx - s * 0.8f, cy - s,
                                cx + s * 0.8f, cy + s),
                        Ui.dp(getContext(), 2), Ui.dp(getContext(), 2), paint);
                canvas.drawLine(cx - s * 0.42f, cy - s * 0.4f,
                        cx + s * 0.42f, cy - s * 0.4f, paint);
                canvas.drawLine(cx - s * 0.42f, cy, cx + s * 0.42f, cy, paint);
                canvas.drawLine(cx - s * 0.42f, cy + s * 0.4f,
                        cx + s * 0.2f, cy + s * 0.4f, paint);
            } else if (kind == SHIELD) {
                android.graphics.Path p = new android.graphics.Path();
                p.moveTo(cx, cy - r);
                p.lineTo(cx + r * 0.82f, cy - r * 0.62f);
                p.lineTo(cx + r * 0.82f, cy + r * 0.1f);
                p.lineTo(cx, cy + r);
                p.lineTo(cx - r * 0.82f, cy + r * 0.1f);
                p.lineTo(cx - r * 0.82f, cy - r * 0.62f);
                p.close();
                canvas.drawPath(p, paint);
                canvas.drawLine(cx - r * 0.3f, cy, cx - r * 0.05f, cy + r * 0.3f, paint);
                canvas.drawLine(cx - r * 0.05f, cy + r * 0.3f,
                        cx + r * 0.38f, cy - r * 0.32f, paint);
            } else if (kind == SEARCH) {
                canvas.drawCircle(cx - r * 0.2f, cy - r * 0.2f, r * 0.72f, paint);
                canvas.drawLine(cx + r * 0.32f, cy + r * 0.32f,
                        cx + r, cy + r, paint);
            } else if (kind == POWER) {
                canvas.drawArc(new RectF(cx - r * 0.8f, cy - r * 0.8f,
                        cx + r * 0.8f, cy + r * 0.8f), 125f, 290f, false, paint);
                canvas.drawLine(cx, cy - r, cx, cy - r * 0.15f, paint);
            } else if (kind == LINK) {
                canvas.drawCircle(cx - r * 0.4f, cy, r * 0.55f, paint);
                canvas.drawCircle(cx + r * 0.4f, cy, r * 0.55f, paint);
            } else if (kind == CLOSE) {
                float a = r * 0.55f;
                canvas.drawLine(cx - a, cy - a, cx + a, cy + a, paint);
                canvas.drawLine(cx + a, cy - a, cx - a, cy + a, paint);
            } else if (kind == PLUS) {
                float a = r * 0.82f;
                float t = Ui.dp(getContext(), 2.2f);
                canvas.drawRect(cx - a, cy - t / 2f, cx + a, cy + t / 2f, fill);
                canvas.drawRect(cx - t / 2f, cy - a, cx + t / 2f, cy + a, fill);
            } else if (kind == BELL) {
                android.graphics.Path p = new android.graphics.Path();
                p.moveTo(cx - r * 0.75f, cy + r * 0.55f);
                p.lineTo(cx - r * 0.5f, cy - r * 0.45f);
                p.quadTo(cx, cy - r * 1.15f, cx + r * 0.5f, cy - r * 0.45f);
                p.lineTo(cx + r * 0.75f, cy + r * 0.55f);
                p.close();
                canvas.drawPath(p, paint);
                canvas.drawCircle(cx, cy + r * 0.78f, r * 0.16f, fill);
            } else {
                for (int k = 0; k < 3; k++) {
                    canvas.drawCircle(cx - r + k * r, cy,
                            Ui.dp(getContext(), 1.5f), fill);
                }
            }
        }
    }

    public static final class BallChipView extends View {
        private int color = 0xFFFAFAFA;
        private boolean checked = false;
        private final Paint line = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);

        public BallChipView(Context c) {
            super(c);
            line.setStyle(Paint.Style.STROKE);
            fill.setStyle(Paint.Style.FILL);
        }

        public void setColor(int c) {
            color = c;
            invalidate();
        }

        public void setChecked(boolean v) {
            checked = v;
            invalidate();
        }

        @Override
        protected void onDraw(Canvas c) {
            float cx = getWidth() / 2f;
            float cy = getHeight() / 2f;
            float r = Math.min(getWidth(), getHeight()) / 2f;
            float pad = Ui.dp(getContext(), 3f);
            if (checked) {
                line.setColor(Theme.ACCENT);
                line.setStrokeWidth(Ui.dp(getContext(), 2f));
                c.drawCircle(cx, cy, r - pad, line);
            }
            fill.setColor(0xFF3C4655);
            c.drawCircle(cx, cy, r * 0.88f, fill);
            BallArt.draw(c, cx, cy, r * 0.78f, color,
                    BallArt.ST_NORMAL, 1f);
            if (checked) {
                float bx = cx + r * 0.58f;
                float by = cy + r * 0.58f;
                float br = Ui.dp(getContext(), 8f);
                fill.setColor(0xFFFFFFFF);
                c.drawCircle(bx, by, br, fill);
                line.setColor(Theme.ACCENT);
                line.setStrokeWidth(Ui.dp(getContext(), 2f));
                android.graphics.Path p = new android.graphics.Path();
                p.moveTo(bx - br * 0.45f, by);
                p.lineTo(bx - br * 0.08f, by + br * 0.38f);
                p.lineTo(bx + br * 0.48f, by - br * 0.42f);
                c.drawPath(p, line);
            }
        }
    }
}

interface OnValue {
    void on(int v);
}

interface OnToggle {
    void on(boolean on);
}

interface Fmt {
    String text(int v);
}
