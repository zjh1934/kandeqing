<div align="center">

# KanDeQing · 看得清

**Two independent floating balls: hold to magnify, tap to read any text, tap the green ball to hear your clipboard.**

**No internet permission · No OCR · No account · No gestures to memorize · Two balls · Free & open source**

[![version](https://img.shields.io/badge/version-3.9.29-2F6BFF)](https://github.com/zjh1934/kandeqing/releases/latest)
[![Android](https://img.shields.io/badge/Android-7.0%2B-3DDC84)](https://github.com/zjh1934/kandeqing)
[![no internet permission](https://img.shields.io/badge/no%20internet%20permission-0-critical)](https://github.com/zjh1934/kandeqing/blob/main/app/src/main/AndroidManifest.xml)
[![license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![downloads](https://img.shields.io/github/downloads/zjh1934/kandeqing/total?color=orange)](https://github.com/zjh1934/kandeqing/releases)

[Download APK](https://github.com/zjh1934/kandeqing/releases/latest) ·
[Project page](https://zjh1934.github.io/kandeqing/) ·
[中文](README.md)

</div>

---

## What it does in 30 seconds

Two independent floating balls, each draggable on its own:

| Ball | You want to | You do |
|---|---|---|
| **White** | Text is too small | **Hold** → screen magnifies, follows your finger, release to restore |
| **White** | Give your eyes a rest | **Tap white ball** → **tap the text on screen** → it reads from that sentence |
| **Green** | Just copied some text | **Tap the green speaker ball** → reads the clipboard; **tap again** while speaking to stop |
| | Want copies read automatically | Enable "Auto-read new clipboard content" on the Read tab (off by default) |

The green ball appears only when "Copy & Read" is on (default on). Its look follows
the open-source [TapRead](https://github.com/DLWangSan/tapread) green speaker ball.
There is **no double-tap and no gesture conflict** — one tap on the white ball is
always one tap, one tap on the green ball always reads the clipboard.

Android 10+ blocks background clipboard reads, so the green ball briefly obtains
an accessibility focus window to read. No screenshots, no OCR, no network;
clipboard text stays on device and is never written to logs. Android 13+ may show
its own "app read clipboard" toast — that is a system behavior.

**3.9.29 five cleanups from feedback**: the "Adjust" group label is gone — **Rate and Pitch
now sit directly under "How much to read"** in the same card as engine, voice and the preview
button; the long clipboard hint was removed; on the More page both the "Settings" label and the
whole "two balls / Connected" status card were deleted. `Ui.group` now accepts a null title.
**Zoom scale, hold duration, rate, pitch, the accessibility check and both clipboard switches
are all still wired**, locked down by 12 new regression assertions. Before/after:
[docs/app-ui.md](docs/app-ui.md).

**3.9.28 removed the pointless live preview**: the sample sentence and blue ring at the top
of the Magnify page only scaled one line of text while dragging the zoom slider — no help when
actually setting anything. The whole block is gone; the page now starts straight at Parameters.
The now-unused `ZoomPreview` class, `Ui.previewRow` and the `Theme.ROW_PREVIEW` constant were
deleted too. **Zoom scale, hold duration and the behaviour switch still store and refresh
exactly as before.** Before/after: [docs/app-ui.md](docs/app-ui.md).

**3.9.27 bottom sheet rebuilt from the open source**: correction — FluxDown **is fully open
source** ([zerx-lab/FluxDown](https://github.com/zerx-lab/FluxDown), AGPL-3.0); saying it was
closed-source in 3.9.26 was wrong. This time `FluxSheet.kt` and `AddHostSheet.kt` were read:
the sheet now uses `detent=Wrap`, so the card is only as tall as its content (3 options =
3 rows), with the hard-coded height and the redundant Cancel footer gone. The 24dp grey handle
plus the header form one draggable region: pull down to dismiss (1:1 tracking, 5x damping
upward, >90dp or a fast fling closes it, otherwise it springs back), and the scrim fades as
you drag so the page behind stays visible. Thresholds mirror `dismissPx=90.dp` /
`flingPx=600.dp/s`. 20 code-drawn previews include the drag-in-progress frame: see
[docs/app-ui.md](docs/app-ui.md). **Every switch and callback circuit is still checked one by
one and none was broken.**

**3.9.26 tighter layout & tab gestures**: the oversized 32sp page titles are gone, and the
status/permission card no longer sits on top of every screen like a permanent banner.
Ball status and accessibility permission now live under **More → Settings**, and the More
page is reorganised into **Settings / About / Share / Other** modules. The card no longer
duplicates a switch — the red/green ball at the lower right is still the only one.
Added **horizontal swipe to change tabs**: it yields to sliders, to an open bottom sheet and
to vertical scrolling, refuses to go past the first/last tab, gives one light haptic per
change (controlled by the existing Haptics switch), and restores each page's scroll position.
Three now-unused icon helpers were deleted. **Every switch and callback circuit was checked
one by one and none was broken** (28 circuit assertions in `verify_ui`). 18 code-drawn
previews including before/after, ball states, bottom sheet and swipe guide: see
[docs/app-ui.md](docs/app-ui.md).

**3.9.25 settings UI rebuilt**: the in-app UI now follows the same design
language as the downloader you liked — cool near-white background, large pure-white
rounded cards, grey group labels outside the cards, oversized page titles
(Read / Zoom / Ball / More), clear title/subtitle hierarchy, blue pill buttons,
and a floating white capsule bottom nav with a pale-blue active state. Type scale is
widened (body 16 / caption 12 / title 32), spacing is more generous, and slider rows
use a two-part layout so nothing gets clipped.
**Only one icon tile remains, on the status card**: the first pass put a tile on every
row and mapped several sliders to the same glyph, so three or four identical icons
piled up on one screen. All of those are gone; parameter, switch and status rows are
plain text, while the three action rows are blue text with distinct 20dp line icons.
Accessibility permission is now **a single row** with a small "✓ on" / "open settings"
badge instead of a full-width blue button. The old inline dropdown became a **bottom
sheet**: scrim, drag handle, title + close X, pale-blue selected row with a blue check,
and an outlined Cancel pill.
The key detail is the bottom bar: **four tabs sit inside one white capsule, while the
red/green ball at the lower right is a separate floating button, not the fifth tab**.
That ball is the master on/off switch for the floating balls (tap to toggle; green with
the word 开 = running, red with the word 关 = off). The status card on top only shows
"connected" and no longer duplicates the switch.
**No business logic changed**: switch callbacks, Prefs, text grabbing, zoom, ball
centering, clipboard chain, TTS and diagnostics are untouched. See [docs/app-ui.md](docs/app-ui.md).

**3.9.24 settings switches**: the track is no longer a tinted, nearly invisible
system drawable that left only a grey/blue dot. Both track and thumb are now drawn in
code: **off = solid grey capsule + white knob on the left**, **on = solid blue capsule +
white knob on the right**. Split-track is disabled and tint lists are cleared explicitly,
so state reads at a glance in both themes; the whole row is tappable. No callback wiring changed.

**3.9.23 palette & opacity**: the muted "Qingyou" 7 colors are replaced by a
saturated "Bright" set (snow white / electric blue / emerald / amber / coral /
violet / aqua), each with an auto-chosen dark or white contrast rim so the ball is
easy to spot on both light and dark wallpapers. The speaking ring gets a contrast
under-ring, and its two bars plus the loading dots now use ball color with a dark
outline. **Opacity 100% is now truly opaque**: the old solid ball was a radial
gradient peaking at 90% and fading to fully transparent at the edge; now the inner
80% uses the full alpha and only the outer 20% is a short anti-alias falloff.
Release files are named `kandeqing-v<version>.apk` so every subscription entry is
distinguishable. Before / candidates / after previews are on the Release and Pages.

**Auto-read is best-effort on Android 10+**: the platform only grants clipboard
access to the default IME or the app currently holding input focus, and an
accessibility service is not an exemption. TapRead makes "copy, then tap the ball"
the default for exactly this reason. If nothing is read automatically, tap the
green ball.

## Repository cognition layer (AOCI)

This repository carries a **Git-governed cognition index** maintained with
[AOCI-CODE](https://github.com/aoci-spec/aoci-code): `aoci.txt`,
`aoci.meta.txt`, `aoci.code.txt`, `AGENTS.md` and `.aoci/`. These files are
**not compiled into the APK**, but they govern the source: each managed file has
one FRAS Entry recording its responsibility, strong relations, public contract,
and the non-obvious constraints an agent would otherwise break (ball center must
equal the touch point, 100% opacity must be truly opaque, the text grabber only
gets simpler, the feed must never collapse to a single entry).
`.aoci/baseline.json` binds source SHA-256 digests, and `verify_all.py` blocks
any commit where code changed but cognition did not. See [docs/aoci.md](docs/aoci.md).

**Two kinds of links — do not mix them:**

**1) "New subscription / RSS 2.0 · Atom · JSON Feed" field** (a feed, paste either):

- **Recommended (keep your existing subscription)**: [https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom](https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.atom) (Atom, verified `application/atom+xml`; the CDN may serve a cached copy for a few hours, then the new entry appears automatically)
- No-cache fallback (new entry immediately): [https://raw.githubusercontent.com/zjh1934/kandeqing/main/docs/feed.atom](https://raw.githubusercontent.com/zjh1934/kandeqing/main/docs/feed.atom) — raw returns `text/plain`, so a few strict downloaders may need Atom to be selected manually
- [https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.json](https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/docs/feed.json) (JSON Feed, verified `application/json`)

The feed lists **every historical version** (from qiuqiu 2.0 up to the
current release, one entry per version), newest first. Each `enclosure` / `attachments` points directly at
that version's APK file, never at a Release HTML page, and carries version,
size and SHA256; CI appends a new entry on every release without dropping older
ones. For "always just the newest" use the fixed file URL in section 2.
**Do not** use GitHub's built-in `releases.atom` — its entries link to HTML
pages and cause "server returned HTML page".

**CDN cache**: jsDelivr caches same-named `@main` files for a few hours, so a
new version may appear in the feed slightly later; CI purges the cache after each
release. For an immediate, cache-free feed use the GitHub Pages mirror
`https://zjh1934.github.io/kandeqing/feed.atom`, or just use the fixed file URL
in section 2. The older `docs/subscribe.atom` / `subscribe.json` paths serve the
same file but may still show the old single-entry feed — always subscribe with
`docs/feed.atom` / `feed.json` above.

**2) "New download / direct file" field** (a file URL, not a feed):

- **Recommended** (verified 3.9.29, no CDN staleness, no redirect, permanent): [https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk](https://raw.githubusercontent.com/zjh1934/kandeqing/main/apk/kandeqing-latest.apk)
- Fallback (jsDelivr): [https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/apk/kandeqing-latest.apk](https://cdn.jsdelivr.net/gh/zjh1934/kandeqing@main/apk/kandeqing-latest.apk) — a same-named file can be one release behind at the CDN edge; for the newest, pick the first entry (3.9.23) in the feed, which uses a versioned path with no cache.
- Fallback B (GitHub Pages): [https://zjh1934.github.io/kandeqing/kandeqing-latest.apk](https://zjh1934.github.io/kandeqing/kandeqing-latest.apk)
- Release asset (302 to a signed URL): [https://github.com/zjh1934/kandeqing/releases/latest/download/kandeqing-latest.apk](https://github.com/zjh1934/kandeqing/releases/latest/download/kandeqing-latest.apk)
- For Obtainium-like apps, add the repo `https://github.com/zjh1934/kandeqing`
  and let it resolve the `.apk` asset; use [https://github.com/zjh1934/kandeqing/releases.atom](https://github.com/zjh1934/kandeqing/releases.atom) only for version notices.

Enable the accessibility service once after install; auto-read is best-effort on Android 10+, so tapping the green ball is the reliable path. No sign-up, no login, no network.

```mermaid
flowchart LR
    A["Hollow ring<br/>Idle"] -->|tap| B["Solid ball<br/>Ready to pick"]
    B -->|tap text| C["Ring + two bars<br/>Speaking"]
    C -->|tap again| A
    A -->|hold| D["Magnify / follow"]
    D -->|release| A
    G["Green ball<br/>Copy & Read"] -->|tap| E["Reads clipboard"]
    E -->|tap while speaking| G
    style G fill:#00B578,stroke:#FFFFFF,color:#FFFFFF
    style E fill:#121212,stroke:#00B578,color:#FFFFFF
    style A fill:#121212,stroke:#FFFFFF,color:#FFFFFF
    style B fill:#2F6BFF,stroke:#2F6BFF,color:#FFFFFF
    style C fill:#121212,stroke:#FFFFFF,color:#FFFFFF
    style D fill:#262626,stroke:#FFFFFF,color:#FFFFFF
```

---

## Why there is no equivalent on GitHub

We could not find another open-source project that integrates **live magnification** and **tap-anywhere reading** into one floating ball, one gesture set, one accessibility service. Existing approaches each solve half the problem:

| Approach | Magnify | Tap-to-read | Read aloud | Gestures to learn | Internet / OCR |
|---|:---:|:---:|:---:|:---:|:---:|
| System triple-tap zoom / magnifier apps | ✅ | ❌ | ❌ | some | no |
| Select to Speak / TalkBack | ❌ | partial | ✅ | **yes** | no |
| OCR region readers | ❌ | ✅ | ✅ | drag a box | **screenshot + OCR** |
| Clipboard readers | ❌ | copy first | ✅ | no | no |
| **KanDeQing** | **✅** | **✅** | **✅** | **tap / hold / tap green ball** | **neither** |

**Deliberate design decision:** it reads only the official Android `AccessibilityNodeInfo` tree.
No screenshots, no OCR, no on-device model. That buys instant response, **zero network permission**, and screen content that never leaves the phone.
Standalone clipboard-reader apps only solve that half; KanDeQing also integrates
"copy, then tap the green ball to listen" (plus optional auto-read) into the same
accessibility service, so there is no second app and no second gesture set.
The trade-off: text baked into images, games, or custom-drawn canvases cannot be read.
That is a chosen boundary, not an unfinished feature — use an OCR-based tool if you need that.

> Built for people who **can still see, but strain to read**: presbyopia, low vision, amblyopia, post-op recovery, eye fatigue.
> For users with no usable vision, TalkBack is the better fit.

---

## Install

**[Download the latest APK](https://github.com/zjh1934/kandeqing/releases/latest)** (`kandeqing-v3.9.29.apk` under Assets).

1. Open the downloaded file; if Android warns about unknown sources, choose **Allow / Continue** (standard for any sideloaded app).
2. Open the app, then go to **Settings → Accessibility → KanDeQing → On**.
3. Two balls appear at the screen edge (white + green speaker). Done.

On Huawei / Xiaomi / OPPO / vivo, set the app to **Unrestricted** in battery settings, otherwise the ROM may silently disable the accessibility service.

Since 3.7 the signing key is fixed, so new versions install over the old one without uninstalling.

---

## What you can tune

Four tabs: **Voice / Zoom / Ball / More**.

- **Voice**: TTS engine, voice (friendly Chinese names), rate, pitch, try-it button, and **Read how much** (one sentence / to paragraph end / to screen bottom)
- **Read / Clipboard**: double-tap reading was removed in favour of two switches —
  **Copy & Read** (on by default; the green ball exists only while it is on) and
  **Auto-read new clipboard content** (off by default)
- **Zoom**: 1.5–5.0×, hold threshold, whether the ball grows while magnifying
- **Ball**: size, opacity (100% is truly opaque since 3.9.23), idle dimming, snap to edge, haptics, 7 saturated "Bright" colors
- **More**: follow-system / light / dark theme, share with family, contact, **Diagnostics & logs** (view / copy / export / clear; state and counts only, never the read text)

There is deliberately no password-field special case: verification codes, short strings and pure numbers are skipped by the clipboard reader, but screen text is read wherever you tap.

Every page has a **Restore defaults** button.

---

## Privacy, by construction

**The app does not request `INTERNET` at all.** This is not a promise — Android simply never grants the capability. Verify it in [AndroidManifest.xml](app/src/main/AndroidManifest.xml).

- Text read from screen lives in memory for a few seconds and is gone
- Logs record only app state (pressed / started speaking / how many segments), **never the text**
- No third-party SDK, no analytics, no ads, no accounts

See [Privacy](docs/privacy.md).

| Permission | Why |
|---|---|
| Accessibility service | draw the ball, read screen text, control magnification — the only way |
| Vibrate | haptic confirmation; can be turned off |
| Foreground service + notification | keep the service alive; notification is dismissible |

---

## Known limits

- Cannot read **text inside images**, canvas-drawn text, or most games — tree only, no OCR
- Depends on apps exposing text to accessibility
- Magnification scales pixels, it does not re-layout text (edges look soft)
- Not on any app store; update by downloading a new APK
- `targetSdkVersion 29` kept for AIDE builds; a store release would need 33+

Full details in [docs/开发者.md](docs/%E5%BC%80%E5%8F%91%E8%80%85.md) and [CHANGELOG.md](CHANGELOG.md).

---

## For developers

Pure Java, no third-party runtime dependencies, `compileSdk 30 / minSdk 24 / targetSdk 29`.
Architecture, the text-grabbing pipeline, the magnification coordinate formula, self-checks and build instructions: [docs/开发者.md](docs/%E5%BC%80%E5%8F%91%E8%80%85.md).
Push to `main` triggers a fixed-key build that writes the APK back to `apk/` and publishes a Release.

---

## If this helped

**Please ⭐ Star the repo.** There is no marketing budget — stars and shares are the only way people who need this will ever find it.
Found a phone where grabbing fails or the ball drops? Open an [Issue](https://github.com/zjh1934/kandeqing/issues/new/choose) with model + Android version.

**MIT License** — use it, fork it, ship it; just keep the copyright line.

---

**Topics**: android accessibility service · clipboard reader · two floating balls · screen magnifier · select to speak · tap to read · text to speech · low vision · assistive technology · no OCR · on-device · privacy · elderly · presbyopia · floating ball
