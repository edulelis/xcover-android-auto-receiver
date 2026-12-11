---
title: Canonical installed state
status: current
last_verified: 2026-12-11
last_updated: 2026-12-11
audience: operators, maintainers, and LLM agents
---

# Canonical installed state

This file is the source of truth for what is currently installed, configured, verified, provisional, and pending. Historical snapshots and plans do not override it.

## Hardware and OS

| Item | State | Evidence level |
|---|---|---|
| Receiver | Samsung Galaxy XCover Pro `SM-G715U1` | Verified |
| Android / vendor UI | Android 13 / One UI 5.1 | Verified |
| Firmware / bootloader | `G715U1UEUKEXB2` | Verified in device inventory |
| Security patch | `2024-02-01` | Verified |
| Bootloader | locked; verified boot green; warranty bit 0 | Verified |
| Root | not installed | Verified |
| Projecting phone | Android phone; model intentionally withheld | Verified for the working session |
| Receiver orientation | fixed landscape | Configured and verified |

## Receiver software

| Item | State | Evidence level |
|---|---|---|
| Active app label | Open Headunit | Verified with `aapt` and on-device install |
| Active package | `com.andrerinas.headunitrevived.hfpslc` | Verified |
| Version | `3.2.0-hfp-slc`, version code **104** | Verified on-device after `install -r` on 2026-12-11 |
| Local receiver APK | `tmp/apks/open-headunit-vc104-home-glow-debug.apk` | Installed base APK digest matches the [APK ledger](../apks/README.md) |
| Rollback | Install the saved debug APK with `adb -s <serial> install -r -d tmp/apks/open-headunit-vc103-button-shortcuts-debug.apk`, then relaunch | Verified the saved version 103 APK against the installed digest before updating |
| Public receiver release | `v0.3.0` (version code 95) | Historical public rollback reference |
| Official Open Headunit | installed but disabled as rollback | Verified in cleanup record |
| HeadlessUnit | installed but disabled; not in the validated path | Historical/rollback |
| App default language | English base resources; system locale selected by default | Verified by resources and locale test |

See [`../apks/README.md`](../apks/README.md) for source, certificate, and rollback package details.

## Android Auto transport

| Capability | State |
|---|---|
| Bluetooth wake and HFP SLC | Verified |
| Android Auto Bluetooth messages 1/2/3 | Verified |
| Wi-Fi Direct group | Verified at 5 GHz with the XCover as Group Owner |
| Projection | Verified with Android Auto 17.0 on the exact version-code-95 `v0.3.0` candidate; connection and app-restart reconnection exercised |
| Measured app-restart reconnect | approximately 10 seconds |
| Cold boot reconnect | Verified |
| Second Samsung boot event deduplication | Verified |
| Static BSSID handling | Required on the tested Samsung build; value intentionally not stored |

## Power and maintenance

| Setting or behavior | Current state |
|---|---|
| Start on power connected | enabled; 1.5-second debounce |
| Wake lock | bounded to ten seconds |
| Automatic Native Android Auto retries | external power only; cancelled on power removal; explicit manual connection remains available |
| Secure-lock bypass | not implemented; only a no-credential lock screen can be dismissed |
| Stay awake while powered | enabled for all external power types |
| Unplugged screen timeout | 30 seconds |
| Unplugged idle | Light Doze then Deep Doze allowed |
| Manual brightness | 255 with Samsung Extra Brightness |
| Adaptive brightness / Attention | disabled for predictable behavior |
| Battery Protect | enabled |
| Automatic battery saver | 20% |
| Thermal limits | unchanged |
| Android default launcher | receiver `MainActivity`; One UI Home retained only for rollback |
| Receiver ART filter | `speed` was recorded on the earlier launcher build |
| System animation scales | window, transition, and animator duration all `0.5` |
| Wireless ADB after boot | app may restore `adb_wifi_enabled=1` after one-time `WRITE_SECURE_SETTINGS` grant |
| Programmable key | Android Accessibility service enabled. One press toggles the app’s rain lock, two request display sleep, and a hold and release while lit opens the Android power menu. A physical single press from display sleep woke the SM-G715U1 and cleared the app’s rain-lock state. |

Brightness 255 and Samsung Extra Brightness are intentionally retained because direct-sun legibility is safety-relevant for this installation. Samsung documents Extra Brightness for strong/direct sunlight and notes its higher battery use. The XCover Pro uses a TFT display, so AMOLED burn-in guidance does not apply. Thermal protections remain unchanged; direct-sun, charging, and navigation-load temperature measurement is still pending. See Samsung's [XCover Pro specifications](https://www.samsung.com/us/business/support/owners/product/galaxy-xcover-pro-unlocked/), [Extra Brightness guidance](https://www.samsung.com/us/support/answer/ANS10003662/), and [overheating guidance](https://www.samsung.com/hk_en/support/mobile-devices/how-to-prevent-the-overheating-of-your-galaxy-device/).

## Dedicated home and copy

- **Installed:** the home shows Android Auto, audio output role, receiver settings, a native **Apps** action, and the olive motorcycle image.
- The olive background fades across the full home, centered behind the motorcycle. The former TPMS column is absent. [Physical XCover screenshot](../artifacts/ui/xcover-home-continuous-glow-vc104-20261211.png)
- The receiver app is selected as Android's default `HOME` app. **Apps** is anchored at the left of the 66 dp bottom bar; **Connect** is anchored at the right. Both are 48 dp high with 9 dp top/bottom and matching 9 dp outer insets.
- **Apps** opens the receiver app's built-in two-column drawer. **System settings** is its pinned first item; other enabled launchable apps flow left-to-right and top-to-bottom in alphabetical order. Each card centers its icon and label together. The header has only a Back action: both that action and Android Back return to receiver home, while pressing Back from System Settings returns to the drawer first. One UI Home is not a daily navigation route.
- The idle state does not render `READY` or `PRONTO`. `Connecting…` and `Return` are expressed only through the Android Auto button, with localized accessible state copy.
- App-drawer and System Settings routes open directly, without parked-use confirmation dialogs.
- The rejected clock, power, charge, and battery-temperature dashboard is not present in the installed build.
- Self Mode, USB, CarPlay, local OBD, and unrelated app shortcuts are hidden.
- Dedicated headers and connection progress use `Android Auto` without repeating `Wireless`.
- The adaptive launcher icon keeps the Yamaha mark within Android's safe area.
- UI base resources are English and device-neutral.
- Brazilian Portuguese and existing project locales remain available.
- `DedicatedCopyContractTest` enforces role-based public copy and the generic application label.
- Yamaha/Tracer imagery is enabled in the current build as a personal, non-commercial fair-use theme; it does not imply sponsorship, endorsement, or affiliation.
- The restored layout was verified at 2400×1080 on an Android 15 emulator and on the physical XCover.
- A short programmable-key press toggles application touch. The receiver blocks touch while distinguishing a single press from a double press. Restarting the app restores touch. See [Button shortcuts and rain lock](dedicated-home-ui.md#rain-touch-lock).

## TPMS

| Item | State |
|---|---|
| BLE scan and wheel assignment | Implemented and tested without physical sensors |
| Known decoder candidate | `BR` / service `0x27A5` |
| Physical LEEPEE/MotorCare compatibility | Pending |
| Display unit | PSI; temperature in °C |
| Internal threshold unit | bar |
| Reading freshness | expires after ten minutes |
| Overlay | silent, compact, dismissible, non-modal |
| Simulation | 12 seconds, visibly marked `TEST`, does not mutate telemetry |
| Low/high pressure thresholds | `≤ 1.8 bar` / `≥ 3.6 bar`, provisional |
| High temperature threshold | `≥ 80 °C`, provisional |

Do not treat provisional thresholds as motorcycle tire specifications. Calibrate them separately for front and rear tires after the physical sensors arrive and are compared with a known gauge.

## TPMS — REMOVED from the product 2026-10-06

The purchased LEEPEE kit never advertised BLE even with the manufacturer's own MotorCare app; the owner decided to remove the entire TPMS feature (pairing, cards, alerts, rain-adjacent overlay) from the build. The map-only v0.4.0 candidate contains no TPMS code. The implementation remains in Git history and in the published v0.3.0 release lineage. `docs/tpms-integration.md` is kept as the historical record.

## Fuel overlay (OBD2) — SHELVED 2026-10-06

| Item | State | Evidence level |
| --- | --- | --- |
| Fuel overlay feature (ELM327 client, overlay, settings) | Implemented; Provisional | Clean-patch build from `patches/`; unit suite green (122 tests) |
| Installed on the receiver | Installed 2026-09-04 (Configured) | versionCode 97 installed with `install -r`; installed digest matches ledger; settings and TPMS assignments preserved |
| Consumption self-learning (fuel deltas x speed integration, persisted) | Implemented; Provisional | `FuelLearningEngineTest` green; depends on the bike answering PIDs 0x2F and 0x0D |
| Overlay rendering over projection | Verified on emulator | `artifacts/ui/fuel-overlay-emulator-t0.png`, `...-t30.png` via the `ENABLE_DEDICATED_TESTS` simulation hook |
| Settings screen and persistence | Verified on emulator | Config saved and read back; defaults 18.2 L tank, 4.6 L/100 km |
| BLE ELM327 against a real adapter | Pending | Requires the physical adapter |
| Fuel level PID 0x2F support on the Tracer ECU | Pending | Unconfirmed by research; must be probed on the bike |
| Range estimate (tank x percent / consumption) | Provisional | Defaults provisional until calibrated |
| Incremental patch with fuel feature | Maintained | `patches/open-headunit-tpms-pairing.patch`, SHA-256 `02b20be87aba31f9f7d452e049f6e48c18716aa7977d93fea498f166d97c76ca`; applies and builds from a fresh pinned clone. vc99 installed on the receiver 2026-09-04 (installed digest matches) |
| Dev simulator tool | Maintained | `scripts/obd-sim/` (TCP ELM327 for emulator tests) |

The owner shelved the feature on 2026-10-06 after field attempts could not reach a working
pairing path with the purchased vLinker (no in-practice pairing, no sleep on the always-hot
harness). The implementation is preserved in `patches/experimental/open-headunit-fuel-overlay-vc99.patch`
(clean-patch proven; 122 unit tests) with full design notes in `docs/fuel-obd-integration.md`.
The canonical incremental patch was restored to the v0.3.0 state.

## Historical TPMS source candidate

Version code 95 retains the user-started, 30-second activation capture with stable candidate order. Static inspection of MotorCare 1.3.0 yielded a provisional `TPMS1`/`TPMS2` identity rule and six-digit sensor identifier. Installation is not physical sensor evidence: the actual LEEPEE/MotorCare kit must still be captured before this is considered compatible or able to decode telemetry.

## Disabled package strategy

Cleanup batches use `pm disable-user --user 0`, not removal. Matching rollback scripts re-enable every package. The active architecture preserves System UI, Settings, One UI Home, keyboard, Bluetooth, Wi-Fi, location, Play Services, OTA updater, Package Installer, and internal telephony/connectivity providers.

## Verified test set

- Version 104 applies from the pinned upstream source and passes the full clean-patch build with 78 unit tests. The installed background and home controls were verified on the physical XCover at native 2340×1080 and with a temporary 2400×1080 display-size override. The native size was restored afterward. The app reached home on a cold launch, and the orange-button service was re-enabled and verified bound after the force-stop check.
- On the SM-G715U1, ADB key events toggled the rain lock and turned the display off with a double press. An immediate **Apps** tap after the lock key was blocked, and the same tap opened the drawer after unlock. A timed 750 ms press displayed Samsung’s **Power off** and **Restart** options.
- The owner double-pressed the physical orange key to put the display to sleep, then woke it on the first physical press on version 103. The receiver log recorded both actions. Injected keys from display-off did not exercise the same wake path. The stock Samsung XCover shortcut setting remained disabled for the physical test.

- patched Open Headunit unit tests and `assembleGithubDebug`;
- clean application of both repository patches, full unit suite, and APK assembly for the exact installed `v0.3.0` version-code-95 candidate;
- HFP command parsing/order and optional codec negotiation;
- Native Android Auto projection and reconnect after an app restart with the exact `v0.3.0` candidate;
- landscape layout contracts and cold-start crash regression;
- power-connected wake and unplugged Doze behavior;
- automatic Native Android Auto retry cancellation after a simulated power disconnect, powered retry restoration after reset, and ten-second startup wake-lock release on the physical XCover;
- TPMS parser, assignment, expiration, critical evaluation, localization coverage, and overlay contract;
- physical-device visual checks for the home and simulated TPMS alert;
- physical-device visual checks for the version-code-95 equal-height launcher bar, title-free native two-column drawer, centered card content, direct System Settings route, visible Back action, and Android Back return;
- physical-device rain-lock interception of **Apps** on home and **System settings** inside the native drawer;
- launcher provisioning and its matching One UI Home rollback script, with the receiver restored as the default launcher afterward;
- side-key `keyCode 1015`, home touch interception, and lock/unlock feedback on the physical XCover;
- application-wide and projection-activity touch-lock contract tests;
- Spanish per-app locale followed by return to the device's system locale.

## Open risks and pending validation

1. Validate music, navigation prompts, calls, and microphone with the real intercom.
2. Validate GPS and route resume over a prolonged ride.
3. Measure charging and device temperature under sunlight and navigation load.
4. Test real vehicle power insertion, removal, and brief ignition interruptions.
5. Capture a sanitized advertisement from the physical TPMS kit.
6. Confirm sensor identifier stability and packet format.
7. Calibrate front/rear pressure thresholds against a known gauge.
8. Repeat the touch-lock interception check during a live Android Auto projection.
9. Reassess the Yamaha/Tracer theme if the project's personal, non-commercial scope changes.
10. Repeat the overnight unplugged discharge measurement with version code 95; retry cancellation is verified on the earlier baseline, but the long-duration battery improvement is not yet measured.
11. Repeat display sleep, wake, and the system power menu during live Android Auto projection.

## Public repository privacy state

On 2026-08-05, the public default branch and the existing release tag were rewritten to an anonymized root history after device-specific evidence and identifying commit metadata were removed. A fresh public clone verified the sanitized tree and generic commit identity. No public forks or pull requests were present at that verification point.

The removed object identifiers are intentionally not recorded. They are unreachable from the published branch, tag, and a normal clone, although the hosting provider may temporarily retain unreachable objects for callers who already possess an old identifier. No credential or token exposure was identified. Server-side garbage collection and cached-view removal remain optional follow-up through the hosting provider's support process; no support request has been opened.

Repository ownership remains visible through the hosting platform by design. Removing that association would require transferring the project to a neutral account or organization and is separate from repository-content anonymization.

## Recovery entry points

- ADB discovery: `scripts/connect-wireless.sh <receiver-ip>`
- Package cleanup rollback: `scripts/rollback-cleanup-batch-*.sh`
- Power policy rollback: `scripts/rollback-power-baseline.sh` and `scripts/rollback-unplugged-sleep.sh`
- Boot/ADB rollback: `scripts/rollback-dedicated-boot.sh`
- Orientation rollback: `scripts/rollback-landscape.sh`
- Notification volume rollback: `scripts/rollback-silent-notifications.sh`
- Launcher rollback: `scripts/rollback-dedicated-launcher.sh`
- Receiver performance rollback: `scripts/rollback-receiver-performance.sh`
- Experimental app removal: `adb -s <xcover-serial> uninstall com.andrerinas.headunitrevived.hfpslc`
