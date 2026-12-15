package com.floating.combo;

import android.os.Build;
import android.text.TextUtils;

import java.lang.Class;
import java.lang.reflect.Method;

public final class RomOs {

    public static final int XIAOMI = 1;
    public static final int HUAWEI = 2;
    public static final int OPPO = 3;
    public static final int VIVO = 4;
    public static final int SAMSUNG = 5;
    public static final int MEIZU = 6;
    public static final int HONOR = 7;
    public static final int COMMON = 0;

    private RomOs() {
    }

    private static String prop(String key) {
        try {
            Class<?> c = Class.forName("android.os.SystemProperties");
            Method m = c.getDeclaredMethod("get", String.class);
            m.setAccessible(true);
            return (String) m.invoke(null, key);
        } catch (Throwable t) {
            return "";
        }
    }

    private static String lower(String s) {
        return s == null ? "" : s.toLowerCase();
    }

    private static String brand() {
        return lower(Build.BRAND) + " " + lower(Build.MANUFACTURER) + " "
                + lower(Build.DISPLAY) + " " + lower(Build.PRODUCT);
    }

    public static boolean isHyperOs() {
        String v = lower(prop("ro.miui.ui.version.name"));
        return !TextUtils.isEmpty(prop("ro.mi.os.version")) || v.contains("hyper");
    }

    public static boolean isMiui() {
        return !TextUtils.isEmpty(prop("ro.miui.ui.version.name")) || isHyperOs();
    }

    public static boolean isEmui() {
        return !TextUtils.isEmpty(prop("ro.build.version.emui"))
                || brand().contains("huawei") || brand().contains("honor");
    }

    public static boolean isMagicOs() {
        return !TextUtils.isEmpty(prop("ro.build.version.magic"))
                || lower(Build.MANUFACTURER).contains("honor");
    }

    public static boolean isColorOs() {
        return !TextUtils.isEmpty(prop("ro.build.version.opporom"))
                || brand().contains("oppo") || brand().contains("oneplus")
                || brand().contains("realme");
    }

    public static boolean isOriginOs() {
        return !TextUtils.isEmpty(prop("ro.vivo.os.version"))
                || !TextUtils.isEmpty(prop("ro.vivo.os.name"));
    }

    public static boolean isFuntouchOs() {
        return !TextUtils.isEmpty(prop("ro.build.version.funtouch"))
                || brand().contains("vivo") || brand().contains("iqoo");
    }

    public static boolean isOneUi() {
        return brand().contains("samsung");
    }

    public static boolean isFlyme() {
        return brand().contains("meizu") || !TextUtils.isEmpty(prop("ro.build.version.flyme"));
    }

    public static int which() {
        if (isFlyme()) return MEIZU;
        if (isMiui()) return XIAOMI;
        if (isMagicOs()) return HONOR;
        if (isEmui()) return HUAWEI;
        if (isColorOs()) return OPPO;
        if (isOriginOs() || isFuntouchOs()) return VIVO;
        if (isOneUi()) return SAMSUNG;
        return COMMON;
    }

    public static String name() {
        switch (which()) {
            case XIAOMI: return isHyperOs() ? "小米 / 红米（HyperOS）" : "小米 / 红米（MIUI）";
            case HONOR: return "荣耀（MagicOS）";
            case HUAWEI: return "华为（EMUI / 鸿蒙）";
            case OPPO: return "OPPO / 一加（ColorOS）";
            case VIVO: return isOriginOs() ? "vivo / iQOO（OriginOS）" : "vivo / iQOO（FuntouchOS）";
            case SAMSUNG: return "三星（One UI）";
            case MEIZU: return "魅族（Flyme）";
            default: return "原生 / 其他 Android";
        }
    }

    public static String overlayPath() {
        switch (which()) {
            case XIAOMI:
                return "设置 → 应用设置 → 授权管理 → 应用权限管理 → 显示在其他应用上层 → 看得清";
            case HONOR:
            case HUAWEI:
                return "设置 → 应用和服务 → 应用管理 → 看得清 → 显示在其他应用上层";
            case OPPO:
                return "设置 → 应用管理 → 应用列表 → 看得清 → 权限管理 → 悬浮窗";
            case VIVO:
                return "i 管家 → 应用管理 → 权限管理 → 悬浮窗 → 看得清";
            case SAMSUNG:
                return "设置 → 应用程序 → 看得清 → 在其他应用上层显示";
            case MEIZU:
                return "设置 → 应用管理 → 看得清 → 权限管理 → 悬浮窗";
            default:
                return "设置 → 应用 → 特殊应用权限 → 显示在其他应用上层 → 看得清";
        }
    }

    public static String accessibilityPath() {
        switch (which()) {
            case XIAOMI:
                return "设置 → 更多设置 → 无障碍 → 已下载的服务 → 看得清 → 打开开关";
            case HONOR:
            case HUAWEI:
                return "设置 → 辅助功能 → 无障碍 → 看得清 → 打开开关";
            case OPPO:
                return "设置 → 其他设置 → 无障碍 → 看得清 → 打开开关";
            case VIVO:
                return "设置 → 快捷与辅助 → 无障碍 → 看得清 → 打开开关";
            case SAMSUNG:
                return "设置 → 辅助功能 → 已安装的服务 → 看得清 → 打开开关";
            case MEIZU:
                return "设置 → 辅助功能 → 无障碍 → 看得清 → 打开开关";
            default:
                return "设置 → 无障碍 → 看得清 → 打开开关";
        }
    }

    public static String extraHint() {
        switch (which()) {
            case XIAOMI:
                return "若系统提示「受限制的设置」：手机管家 → 应用管理 → 看得清 → 右上角 ⋮ → 允许受限制的设置，再回来打开开关。";
            case HONOR:
            case HUAWEI:
                return "若开关打不开，先在「设置 → 应用和服务 → 应用管理 → 看得清」里允许自启动与后台活动。";
            case OPPO:
                return "ColorOS 上若找不到开关，可用设置页顶部搜索框搜「无障碍」。";
            case VIVO:
                return "若开启后服务没运行，到 i 管家 → 应用管理 → 权限管理 → 自启动，把看得清打开。";
            default:
                return "找不到入口时，可用系统设置页顶部的搜索框搜「无障碍」。";
        }
    }

}
