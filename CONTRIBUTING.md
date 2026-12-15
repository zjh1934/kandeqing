# 贡献指南

欢迎。这是个很小的项目，**不需要走流程也能帮上忙**，最有用的贡献往往不是代码。

## 最有用的三件事

1. **报一个「抓不到字」的真实现场** —— 机型 + Android 版本、哪个 App 的哪一页、
   点的是字上还是行间、球是转圈后出声 / 提示读不到 / 没反应。截图请先遮掉个人信息。
   这类反馈比 PR 更有价值。
2. **帮长辈装一次，告诉我们卡在哪** —— 哪一步看不懂、哪个牌子的手机路径不一样，
   我们改[图文说明](使用说明.md)。
3. **校对或翻译** —— [英文 README](README.en.md) 需要校对；其他语言放 `README.<lang>.md`
   并在中文 README 顶部挂链接。

## 开发前

```bash
git clone https://github.com/zjh1934/kandeqing.git
cd kandeqing
python3 verify_all.py          # 11 套自检，三轮
```

基于 Android 框架 API 与平台权限模型实现；`compileSdk 30 / minSdk 24 / targetSdk 29`。
厂商 ROM 的权限页适配参考了 [XXPermissions](https://github.com/getActivity/XXPermissions) 的 Intent 分级策略，按本工程的构建方式落地。
沙盒通常没有 Android SDK，**以 GitHub Actions 的真编译为准**。

## 三条不能碰的红线

1. **不申请 `INTERNET` 权限**，不引联网、OCR、截图、统计、广告相关依赖。
2. **只走 Android 官方无障碍树**。读不到图片里的字是已知取舍，不是待修 bug。
3. **抓字链路只做减法**。改 `TextGrabber.java` / `TextLayout.java` 要同步改
   `verify_grabber.py` / `verify_textlayout.py` 的镜像用例。

其余设计约束（两个独立球、球心对齐触点、不透明度 100% 真不透明、诊断日志不记正文、
订阅源每条只有一个 APK 附件）写在 [AOCI 认知卷](docs/aoci.md) 里，改之前先看一眼。

## 提 PR

- 一个 PR 只做一件事，说明「改之前是什么现象、改之后是什么现象」
- 改了受管源码，收尾跑 `python3 tools/aoci_sync.py --refresh` 重建认知 Baseline
- 改了对外页面，先读 [站点契约](docs/SITE.md)：页面按三层受众登记，章节顺序不许自创，
  版本号不写死，`verify_pages.py` 会逐页校验
- 定稿前把改动用代码画出来看一眼，不合适先改再交

## 反馈去哪

| 类型 | 去哪 |
|---|---|
| 装不上 / 点不动 | [给长辈的说明](使用说明.md) → 还不行就 [提 Issue](https://github.com/zjh1934/kandeqing/issues/new/choose) |
| 聊聊用法、机型经验 | [Discussions](https://github.com/zjh1934/kandeqing/discussions) |
| 隐私或安全 | [SECURITY.md](SECURITY.md) 里的私下渠道 |
| 社区相处方式 | [行为准则](CODE_OF_CONDUCT.md) |
