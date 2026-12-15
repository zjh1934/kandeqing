package com.floating.combo;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.view.View;

public final class ArrowView extends View {

    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private int dir;

    public ArrowView(Context c, int dir) {
        super(c);
        this.dir = dir;
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeCap(Paint.Cap.ROUND);
        p.setStrokeJoin(Paint.Join.ROUND);
    }

    public void setDir(int d) {
        dir = d;
        invalidate();
    }

    @Override
    protected void onDraw(Canvas c) {
        super.onDraw(c);
        float w = getWidth(), h = getHeight();
        float u = Ui.dp(getContext(), 2);
        p.setColor(Theme.ACCENT);
        p.setStrokeWidth(u);

        float sx, sy, ex, ey;
        if (dir == RomOs.ARROW_UP_RIGHT) {
            sx = w * 0.18f; sy = h * 0.82f;
            ex = w * 0.78f; ey = h * 0.20f;
        } else if (dir == RomOs.ARROW_RIGHT) {
            sx = w * 0.16f; sy = h * 0.50f;
            ex = w * 0.80f; ey = h * 0.50f;
        } else {
            sx = w * 0.50f; sy = h * 0.16f;
            ex = w * 0.50f; ey = h * 0.80f;
        }
        c.drawLine(sx, sy, ex, ey, p);

        float ang = (float) Math.atan2(ey - sy, ex - sx);
        float a = Ui.dp(getContext(), 11);
        Path head = new Path();
        head.moveTo(ex, ey);
        head.lineTo(ex - a * (float) Math.cos(ang - 0.45f),
                ey - a * (float) Math.sin(ang - 0.45f));
        head.moveTo(ex, ey);
        head.lineTo(ex - a * (float) Math.cos(ang + 0.45f),
                ey - a * (float) Math.sin(ang + 0.45f));
        c.drawPath(head, p);

        p.setColor(Theme.SUCCESS);
        p.setStrokeWidth(u * 1.3f);
        c.drawCircle(ex, ey, Ui.dp(getContext(), 11), p);
        p.setColor(Theme.ACCENT);
    }
}
