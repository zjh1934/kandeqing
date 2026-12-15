package com.floating.combo;

import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.provider.Settings;

import java.util.ArrayList;
import java.util.List;

public final class PermissionIntents {

    private PermissionIntents() {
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

    public static boolean gotoAccessibility(Context c) {
        return startFirst(c, accessibilityIntents());
    }
}
