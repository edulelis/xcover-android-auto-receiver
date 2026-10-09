---
title: Fuel overlay (OBD2)
status: shelved
audience: operators, maintainers, and LLM agents
last_updated: 2026-09-04
---

# Fuel overlay (OBD2) — SHELVED

**Status: shelved on 2026-10-06 by owner decision.** Field attempts did not reach a working
end-to-end path: the vLinker BLE adapter could not be paired in practice, the purchased unit did
not sleep on the always-hot harness (battery risk — unplug it), and no ECU PID question was ever
answered. The complete implementation is preserved as
`patches/experimental/open-headunit-fuel-overlay-vc99.patch` (clean-patch proven, 122 unit tests)
and can be revived from there without rewriting anything. The receiver was rolled back to the
v0.3.0 release. Everything below documents the experiment as it was built.

This document owns the projection-only fuel overlay: a small, silent pill in the bottom-right corner over the Android Auto video that shows the fuel tank percentage reported by an ELM327-compatible OBD2 adapter and a range estimated from user-configured tank and consumption values.

## Product decision record

- 2026-08-05: local OBD telemetry was excluded from the dedicated home because RPM and engine temperature already exist on the motorcycle display. That rejection was about the home dashboard.
- 2026-10-06: the owner revoked the exception and shelved the feature (see banner above).
- 2026-09-04: new product decision by the owner. The stock Tracer 900/GT instrument cluster does not expose a fuel percentage, so a small projection-only overlay showing fuel percent and estimated range was approved. The dedicated home remains unchanged: no OBD shortcut, no telemetry cards, no new home zone.

The overlay is informational only. It never requests touch input, never shows riding instructions, and hides itself unless a fresh reading exists. Text updates are hysteresis-gated (percent >= 1 point, range >= 5 km) so sender quantization and the drifting learned average never make the number tick.

## Architecture

| Component | Location | Role |
| --- | --- | --- |
| `obd/ElmTransport` + `TcpElmTransport` + `BleElmTransport` | app source, `obd/` package | Blocking ELM327 channel over TCP (dev/test) or Bluetooth LE (deployment) |
| `obd/ElmProtocol` | pure parser | Cleans ELM327 replies; parses Mode 01 PID 0x2F (and 0x0D/0x5E helpers) |
| `obd/FuelLearningEngine` | pure estimator | Self-learning consumption: smoothed level deltas x speed-integrated distance, distance-decayed average, refuel detection, persisted snapshot |
| `obd/ElmFuelPoller` | pure state machine | Init (`ATE0 ATL0 ATS0 ATH0 ATSP0`), polls `012F` every 3 s, reconnects after 3 transport failures, detects `NO DATA` |
| `obd/ObdRepository` | singleton in `AppComponent` | Config persistence (device-protected prefs `obd_fuel`), poll lifecycle, `FuelState` StateFlow, settings probe, test-only simulation |
| `AapProjectionActivity` | projection overlay | Renders `fuel_overlay` pill; starts polling `onResume`, stops `onPause` (same activity-bound pattern as the TPMS scan) |
| `main/ObdSettingsFragment` | settings | Transport, BLE adapter picker, TCP host/port, tank liters, consumption, connection test, save |
| `scripts/obd-sim/` | repository tool | Fake ELM327 TCP server for emulator tests |

The BLE transport targets the de-facto ELM327 service layout `FFE0`/`FFE1` with an `FFF0` fallback (Vgate iCar Pro, vLinker BLE, and most BLE clones). Polling rides on the projection activity like the passive TPMS scan: no services, no alarms, no idle-defeating work when the overlay is not visible.

## Data integrity rules

- Fuel percentage comes only from Mode 01 PID `0x2F` (`A*100/255`). Missing or unsupported data hides the pill; nothing is fabricated.
- Range is an estimate: `tankLiters x percent / 100 / consumptionLPer100Km x 100`. It is never presented as vehicle-reported or manufacturer data. Tank defaults to 18.2 L (Tracer 900/GT) and consumption to 4.6 L/100 km; both are provisional until calibrated against the physical bike.
- Route distance from the projected phone (Google Maps) is not available to the receiver: Android Auto projection is one-way video plus input. The rider compares the estimated range against the visible ETA manually. Do not add a companion app on the phone to bridge this.
- On repeated `NO DATA` answers the poller reports `UNSUPPORTED_PID` and the pill hides; the settings test button shows an explicit message instead of a fake value.

## Consumption learning (automatic, zero input)

The rider never enters consumption data. `FuelLearningEngine` derives it from the bike itself:

- **Fuel burned**: the raw 0x2F level is smoothed (alpha 0.15 per 3 s sample) and fuel is counted only in whole sender steps of the smoothed estimate, so tank slosh (transient wobble smaller than one step) cannot inflate the burn. Rises are never fuel.
- **Distance**: trapezoidal integration of PID 0x0D speed per poll sample. No GPS, no permissions.
- **Average**: exponential window over distance (half-life 100 km), so recent riding style dominates gradually while long-term behavior persists. Result clamped to 2.5–8.0 L/100 km.
- **Idle**: fuel burned without distance is carried into the next driven segment, so idle-heavy riding correctly worsens the average.
- **Refuel detection**: a raw-level rise worth >= 0.5 L (far above slosh) resyncs the counting base, is logged, and learning continues with the same memory.
- **Trust gating**: the overlay shows range only after >= 50 km of learned distance. Before that it shows only the percentage — no invented numbers.
- **Persistence**: the full state (accumulators, level estimate, counted base, speed/time baseline) is cached in the app's device-protected preferences (`obd_fuel`, `learned_*` keys) every 10 km and on stop. It survives reboots, app restarts, and `adb install -r` updates. The app resumes from the last ride.
- **Degradation**: if the ECU answers `NO DATA` for 0x0D, learning is disabled once (logged), and the manual consumption field remains the fallback.

## Validation state

| Item | State | Evidence |
| --- | --- | --- |
| ELM327 parser, poller, range math (unit tests) | Verified | `ElmProtocolTest`, `ElmFuelPollerTest`, 114-test suite green |
| TCP simulator protocol contract | Verified | `scripts/obd-sim/` answers verified with a scripted client; `TcpElmTransportTest` (gated on loopback availability in the test JVM) |
| Settings UI, persistence, summary | Verified on emulator | Saved config reads back as `On · TCP ...`; fragment renders defaults 18.2 L / 4.6 L/100 km |
| Field diagnostics panel + one-tap log sharing | Verified on emulator | `obd_diagnostics` renders state/counters/adapter; share reuses `LogExporter` |
| OBD evidence logging (poller, transports, scan) | Verified (unit + emulator) | Poller log-callback test; BLE MAC truncated in all log lines |
| Consumption learning | Verified (unit) | `FuelLearningEngineTest`: 300 km synthetic ride converges within 0.4 L/100km; slosh neutral; refuel detected; snapshot round trip; speed-missing degradation |
| Overlay rendering during projection | Verified on emulator | `artifacts/ui/fuel-overlay-emulator-t0.png`, `...-t30.png` (simulation hook, value decreases live) |
| BLE ELM327 client against a real adapter | Pending | Requires the physical adapter |
| PID 0x2F support on the Tracer ECU | Pending | Unconfirmed by research; must be probed on the bike (research found no owner report of Mode 01 fuel level on Yamaha CP3 ECUs) |
| Consumption/tank calibration | Pending | Requires fill-ups and a known gauge |
| Overlay legibility and touch pass-through during live projection | Pending | Requires the physical receiver and phone |
| Adapter wiring and power safety | Pending | Adapter must use ignition-switched power or proven auto-sleep; a cheap always-on adapter drains a small motorcycle battery |

## Adapter requirements

- The app speaks ELM327 over Bluetooth LE (`FFE0`/`FFE1`, `FFF0` fallback) or TCP. The Bluetooth radio coexists with the Wi-Fi Direct group used by Android Auto.
- **Bluetooth Classic (SPP) adapters do not work with the current build.** Listing tells: "Bluetooth 2.0", pairing PIN (0000/1234/6789), "can't support iOS", Torque-only compatibility. An SPP transport could be added later, but it would require Android system-level pairing.
- The PIC18F25K80-based "Hardware V1.5" clone class is the right chip generation — buy one only if the listing explicitly states Bluetooth 4.0/BLE/dual mode, and ideally with a power switch and auto-sleep for an always-hot harness connection.
- **OBDeleven V3 is not compatible.** It is a proprietary VCI that only speaks to the official OBDeleven app (no ELM327 mode, no third-party apps, no Yamaha motorcycle coverage: licensed brands are VAG/BMW/Toyota/Ford cars). Keep it for the car through its own app.

## Field test protocol (no PC attached)

1. Before riding: confirm the fuel overlay build is installed (versionCode 96, ledger "Development build"), the receiver has Bluetooth on, and the adapter is wired to a switched or sleep-protected power feed.
2. Parked, ignition on: Settings → Fuel overlay → Bluetooth → **Select adapter**. The scan logs every candidate (name, RSSI, truncated address). If the adapter does not appear, it is usually connected to another device or not advertising.
3. Select the adapter, then **Test connection**. Read the result line and the **Diagnostics** panel (state, last reading, last error, poll counters, last answer).
4. Save, open Android Auto projection, and confirm the pill appears with a plausible percent.
5. On any failure: Fuel overlay → **Share logs**, send the exported `HUR_Log_*.txt` file, and note what the Diagnostics panel showed. The log contains the complete GATT/ELM327 trace (scan candidates, connect attempts, init replies, every poll with raw hex, reconnects) with Bluetooth addresses truncated to the last 4 characters and no personal data.
6. Log capture follows the app's Debug settings (`log_source`, `log_level`): the default logcat ring buffer is enough for short sessions; for a full ride set the source to `APPLOG_FILE` and start capture before leaving.

## Known environment note

On a Play Store (user) emulator image, sockets created by the application process failed to connect while shell clients reached the same listeners. This blocked the live TCP loop on the emulator and is documented in `scripts/obd-sim/README.md`. The `ENABLE_DEDICATED_TESTS` simulation hook (`EXTRA_TEST_FUEL_OVERLAY` intent extra on `AapProjectionActivity`) exercises the overlay and the `FuelState` render path without any transport; it is dead code in release builds.

## Rollback

The feature is opt-in and default-off. Disabling it in settings stops all polling. Removing the APK follows the receiver rollback in `README.md`; uninstalling erases the `obd_fuel` preferences (fuel assignments do not exist, nothing else is lost).
