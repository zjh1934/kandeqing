package com.floating.combo;

import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import java.util.ArrayList;
import java.util.List;

public final class PermissionIntents {

    private PermissionIntents() {
    }

    public static boolean canDrawOverlays(Context c) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) {
            return true;
        }
        return Settings.canDrawOverlays(c);
    }

    public static boolean accessibilityEnabled(Context c) {
        try {
            String s = Settings.Secure.getString(c.getContentResolver(),
                    Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES);
            return s != null && s.contains(c.getPackageName());
        } catch (Throwable t) {
            return false;
        }
    }

    private static Uri pkgUri(Context c) {
        return Uri.parse("package:" + c.getPackageName());
    }

    public static List<Intent> overlayIntents(Context c) {
        List<Intent> list = new ArrayList<Intent>();
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R
                    && !RomOs.isHyperOs() && RomOs.isMiui()) {
                list.add(new Intent("miui.intent.action.APP_PERM_EDITOR")
                        .putExtra("extra_pkgname", c.getPackageName()));
            }
            if (RomOs.isFlyme()) {
                list.add(new Intent("com.meizu.safe.security.SHOW_APPSEC")
                        .putExtra("packageName", c.getPackageName()));
            }
            list.add(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION)
                    .setData(pkgUri(c)));
            list.add(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION));
        }
        list.add(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                .setData(pkgUri(c)));
        list.add(new Intent(Settings.ACTION_MANAGE_APPLICATIONS_SETTINGS));
        list.add(new Intent(Settings.ACTION_APPLICATION_SETTINGS));
        list.add(new Intent(Settings.ACTION_SETTINGS));
        return list;
    }

    public static List<Intent> accessibilityIntents() {
        List<Intent> list = new ArrayList<Intent>();
        list.add(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS));
        list.add(new Intent(Settings.ACTION_SETTINGS));
        return list;
    }

    private static boolean resolvable(Context c, Intent i) {
        try {
            PackageManager pm = c.getPackageManager();
            return pm != null && !pm.queryIntentActivities(i,
                    PackageManager.MATCH_DEFAULT_ONLY).isEmpty();
        } catch (Throwable t) {
            return false;
        }
    }

    public static boolean startFirst(Context c, List<Intent> list) {
        for (Intent i : list) {
            if (!resolvable(c, i)) {
                continue;
            }
            try {
                Intent j = new Intent(i);
                if (!(c instanceof android.app.Activity)) {
                    j.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                }
                c.startActivity(j);
                return true;
            } catch (Throwable t) {
                Log.i("perm", "跳转失败，试下一个：" + i.getAction());
            }
        }
        return false;
    }

    public static boolean manageOverlay(Context c) {
        return startFirst(c, overlayIntents(c));
    }

    public static boolean gotoAccessibility(Context c) {
        return startFirst(c, accessibilityIntents());
    }

    public static boolean gotoRestrictedSettings(Context c) {
        List<Intent> list = new ArrayList<Intent>();
        if (RomOs.isMiui()) {
            list.add(new Intent("miui.intent.action.APP_PERM_EDITOR")
                    .putExtra("extra_pkgname", c.getPackageName()));
        }
        list.add(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                .setData(pkgUri(c)));
        list.add(new Intent(Settings.ACTION_APPLICATION_SETTINGS));
        return startFirst(c, list);
    }

    public static boolean gotoBrandPermissionPage(Context c) {
        List<Intent> list = new ArrayList<Intent>();
        if (RomOs.isMiui()) {
            list.add(new Intent("miui.intent.action.APP_PERM_EDITOR")
                    .putExtra("extra_pkgname", c.getPackageName()));
        }
        if (RomOs.isFlyme()) {
            list.add(new Intent("com.meizu.safe.security.SHOW_APPSEC")
                    .putExtra("packageName", c.getPackageName()));
        }
        list.add(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                .setData(pkgUri(c)));
        list.add(new Intent(Settings.ACTION_SETTINGS));
        return startFirst(c, list);
    }
}
