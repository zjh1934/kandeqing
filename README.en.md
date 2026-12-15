# KanDeQing (看得清)

**Version 3.9.32** · [CI build passing](https://github.com/zjh1934/kandeqing/actions/workflows/build-apk.yml) · [MIT](LICENSE) · Android 7.0+ · **no INTERNET permission**

An Android assistive tool for people who struggle with small text. **Two independent floating balls**: hold the white ball to magnify the screen, tap once to have on-screen text read aloud, and tap the green ball to hear whatever you just copied.

Text comes from Android's official accessibility tree and is handed to the system TTS engine locally, then released. No account, no network, no OCR — the `INTERNET` permission is simply not requested. It is not a promise not to upload; the app has no capability to do so.

**→ [Download the APK](https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk)** · [Project site](https://zjh1934.github.io/kandeqing/) · [中文](README.md) · [Illustrated guide](使用说明.md)

![The four settings pages: Read, Magnify, Ball, More](docs/preview/ui_3929_all.png)

## Quickstart in three steps

1. **Install, grant the overlay permission once** — download `kandeqing-latest.apk`, install, then open the app.
   A dialog asks for "Display over other apps"; tap **Grant** and enable it. The permission is used only for the guide panel below.
   → The app appears in your launcher and a green ball marked **On** sits at the bottom right.
2. **Enable accessibility once** — tap the single accessibility row to open a **step-by-step guide with arrows**
   for your brand (Xiaomi / Huawei·Honor / OPPO·OnePlus / vivo·iQOO / Samsung / AOSP). Each step has a button
   that jumps straight to that page (Xiaomi starts with "restricted settings"); returning advances the guide,
   and it dismisses itself when the service is running.
   → The green ball stays **On** and the white ball appears. You only do this once.
3. **Remember three sentences** — hold the white ball to magnify; tap a word to hear it; after copying, tap the green ball.
   → The red/green ball at the bottom right is the master switch: green **On**, red **Off**, one tap to toggle.

If installation fails, a ball is missing, or you cannot find the accessibility setting, see the [illustrated guide](使用说明.md).

## What it does

| Action | How | What you get |
|---|---|---|
| **Magnify** | Hold the white ball and move your finger | Screen content enlarged; the ball centre stays exactly under your finger |
| **Read screen** | After releasing, tap a word — or just tap the white ball | Reads from that word down, to the bottom of the screen or one sentence, configurable |
| **Read clipboard** | Copy text, then tap the green ball | Hears what you copied. "Auto-read after copy" is optional |

The three actions never fight each other. Both balls can be dragged anywhere independently. The Read page controls rate, pitch, voice, zoom scale, hold duration and how much to read; the Ball page controls size, opacity (100% is genuinely opaque) and seven bright colours; the More page holds diagnostics.

## What it does not do

- **No text inside images** — accessibility tree only, no OCR. This is a deliberate trade-off, not a pending bug.
- **Not on any app store** — download only from this repository. Fixed signing key, so upgrades install over the top.
- **Cannot flip the switches for you** — both permissions must be confirmed by you in system settings; the app explains the path and takes you there.
- **Settings hides third-party overlays** — since Android 12, `HIDE_OVERLAY_WINDOWS` / `SYSTEM_FLAG_HIDE_NON_SYSTEM_OVERLAY_WINDOWS` hide non-system overlays on Settings and the accessibility warning dialog, to stop overlay-based coercion of the accessibility switch. When the service is already running the guide uses the trusted `TYPE_ACCESSIBILITY_OVERLAY`; on first enable, the in-app arrow guide is the reliable path.
- **Clipboard auto-read is best-effort** — since Android 10 the system restricts background clipboard access. **Tapping the green ball after copying is the reliable path.** Android 13 may show its own "clipboard accessed" toast.
- **Not for** full-page image recognition, cloud voices, or cross-device sync.

## Privacy

No `INTERNET` permission. Text read from the screen is never written to a file, database, log, or network request; diagnostics record only gestures, states, errors and character counts. Verification codes, very short strings and digit-only text are skipped. Full details: [Privacy](docs/privacy.md).
The vendor-specific settings intents follow the tiered-intent approach from [XXPermissions](https://github.com/getActivity/XXPermissions).

## Download and updates

- **Latest APK, permanent link**: `https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk`
- **Every historical version, single attachment per entry**: `https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom`
- A Release page, the repository home, and an Atom feed are three different things. Never paste a web page URL into a downloader's "new download task" field. Comparison: [project site](https://zjh1934.github.io/kandeqing/#download).

## Documentation by reader

| You are | Start here |
|---|---|
| Using it, or setting it up for a relative | [Illustrated guide](使用说明.md) · [FAQ](https://zjh1934.github.io/kandeqing/#faq) |
| Wondering where the data goes | [Privacy](docs/privacy.md) · [Security & reporting](SECURITY.md) |
| Reporting a problem | [Open an issue](https://github.com/zjh1934/kandeqing/issues/new/choose) · [Discussions](https://github.com/zjh1934/kandeqing/discussions) |
| Changing code | [Contributing](CONTRIBUTING.md) · [Developer docs](docs/开发者.md) |
| Curious why the pages look like this | [Site contract](docs/SITE.md) · [Web design](docs/design.md) · [App UI](docs/app-ui.md) |
| Looking for a specific release | [CHANGELOG](CHANGELOG.md) |

<details>
<summary>FAQ</summary>

**Cannot find the ball?** Set opacity to maximum and pick a high-saturation colour. The green ball only exists while "Copy & Read" is on.
**No sound?** Make sure a TTS engine with a voice you need is installed, then tap "Try one sentence" on the Read page; try another engine or voice.
**Auto-read silent?** Most apps emit no accessibility event on copy and background clipboard reads are restricted — tap the green ball instead.
**Worried about verification codes?** Those, very short strings and digit-only text are skipped; otherwise turn "Auto-read after copy" off.
**Want the log?** More → About → View diagnostics. Copy, export or clear it; it contains none of the text you read.

</details>

## Contributing and license

All feedback is welcome, especially "this app, this page, this word could not be read" — real-world reports are worth more than code here. See [CONTRIBUTING.md](CONTRIBUTING.md).

MIT © 2026 zjh1934. A tool for people with low vision should not make anyone squint, including at its own documentation.
