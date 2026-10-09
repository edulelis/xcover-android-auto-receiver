---
title: ELM327 WiFi/TCP simulator
status: maintained
audience: maintainers and LLM agents
---

# ELM327 simulator (development/test tool)

`elm327_sim.py` is a fake ELM327 OBD2 adapter that listens on TCP port 35000 (the WiFi-adapter wire protocol). It exists so the receiver app's fuel overlay and OBD client can be developed and exercised on an emulator or device without a vehicle or a physical adapter.

The deployed bike path is Bluetooth LE and cannot be simulated this way; TCP transport exists in the app for development tests only (the receiver's Wi-Fi is owned by the Android Auto Wi-Fi Direct group during projection, so a WiFi OBD2 adapter must never be used on the bike).

## Usage

```sh
# Static 63% fuel, default port 35000
python3 scripts/obd-sim/elm327_sim.py --fuel 63

# Fuel sawtooth 100% -> 0% over 120 s (visual demo of live updates)
python3 scripts/obd-sim/elm327_sim.py --fuel-cycle 120

# Live control from stdin: a bare number sets fuel %, plus `speed N`, `rpm N`, `rate N`
python3 scripts/obd-sim/elm327_sim.py --stdin
```

Point the receiver app at it through the Fuel overlay settings (transport TCP): on an Android emulator use host `10.0.2.2`, port `35000`.

## Supported PIDs (Mode 01)

| Command | Meaning | Reply shape |
|---|---|---|
| `0100` | supported-PID mask (block 0x01-0x20) | `41 00 10 1A 80 02` |
| `0120` | supported-PID mask (block 0x21-0x40) | `41 20 00 00 02 00` |
| `0140` | supported-PID mask (block 0x41-0x60) | `41 40 00 00 14 00` |
| `0104` | calculated engine load | `41 04 XX` |
| `010C` | engine RPM | `41 0C XX XX` |
| `010D` | vehicle speed | `41 0D XX` |
| `010F` | intake air temperature | `41 0F XX` |
| `0111` | throttle position | `41 11 XX` |
| `011F` | runtime since start | `41 1F XX XX` |
| `012F` | fuel tank level input | `41 2F XX` (`A*100/255` percent) |
| `015C` | engine oil temperature | `41 5C XX` |
| `015E` | engine fuel rate | `41 5E XX XX` (`(A*256+B)/20` L/h) |

Standard AT commands (`ATZ`, `ATI`, `ATE0/1`, `ATL0/1`, `ATS0/1`, `ATH0/1`, `ATSP0`, `ATRV`, `AT@1`) are answered; unknown `AT*` commands get `OK`; unsupported PIDs get `NO DATA`. The first Mode 01 request on a connection is preceded by `SEARCHING...`, matching real adapter behavior. Echo is on until `ATE0`.

## Notes

- Stdlib only; no third-party dependencies.
- The app also ships a test-only simulation hook (`EXTRA_TEST_FUEL_OVERLAY` on `AapProjectionActivity`, gated by `BuildConfig.ENABLE_DEDICATED_TESTS`) that exercises the overlay without any transport. See `docs/fuel-obd-integration.md`.
- One observed environment quirk: on a Play Store (user) emulator image, sockets created by an application process failed to connect even to loopback listeners while shell clients succeeded. That is an emulator-environment artifact, not app behavior; the BLE path on the physical receiver does not depend on any of this.
