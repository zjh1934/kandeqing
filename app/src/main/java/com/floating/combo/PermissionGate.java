package com.floating.combo;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.os.Build;
import android.widget.ScrollView;
import android.widget.TextView;

public final class PermissionGate {

    private PermissionGate() {
    }

    public static void requestIfNeeded(final Activity a) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M
                || PermissionIntents.canDrawOverlays(a)) {
            return;
        }
        TextView body = new TextView(a);
        body.setText("为了让开启无障碍那几步一直看得见，需要一个「显示在其他应用上层」的权限：\n\n"
                + "跳到系统设置页之后，本应用会被压到后台，普通弹窗就看不见了。"
                + "有了悬浮窗权限，才能在你翻系统设置的时候，把「"
                + RomOs.name() + "」对应的路径浮在上面一步步提示。\n\n"
                + "这个权限只用来显示引导面板，不读取屏幕内容、不联网、不上传。\n\n"
                + "本机路径：" + RomOs.overlayPath());
        body.setTextSize(17);
        body.setTextColor(Theme.TEXT);
        body.setLineSpacing(Ui.dp(a, 5), 1f);
        int p = Ui.dp(a, 22);
        body.setPadding(p, p, p, p);
        ScrollView scroll = new ScrollView(a);
        scroll.addView(body);

        new AlertDialog.Builder(a)
                .setTitle("需要悬浮窗权限来引导开启")
                .setView(scroll)
                .setCancelable(true)
                .setPositiveButton("去授权", new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface d, int w) {
                        if (!PermissionIntents.manageOverlay(a)) {
                            Ui.toast(a, "打不开设置页，请手动找一下悬浮窗权限", false);
                        }
                    }
                })
                .setNegativeButton("以后再说", null)
                .show();
        Log.i("perm", "弹窗索取悬浮窗权限：" + RomOs.name());
    }
}
