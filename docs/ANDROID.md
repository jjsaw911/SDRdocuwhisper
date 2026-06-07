# Android Architecture

The Android app brings SDRdocuwhisper's trunk-tracking to a phone: two RTL-SDR
dongles on a **powered USB-OTG hub**, native decode on-device, and a Jetpack
Compose dashboard. It mirrors the [macOS architecture](ARCHITECTURE.md) — same
three layers, same two-dongle control + voice-follower design — re-homed onto
Android's USB host stack.

> **Scope:** standalone now, companion later. The app does its own capture +
> decode + dashboard. The decode/orchestration layer sits behind a clean event
> interface, so the same UI can later subscribe to a *remote* host (e.g. the Mac
> build) instead of a local one.

```
┌──────────────────────────────────────────────────────────────┐
│              Jetpack Compose Dashboard (Android)               │
│   talkgroups · spectrum · decoded messages · recordings · log  │
└───────────────▲──────────────────────────────────────────────-┘
                │  in-process event Flow  (later: remote WebSocket)
┌───────────────┴───────────────────────────────────────────────┐
│                 Orchestration / Decode Layer                   │
│   TrunkController (control-plane) ──grants──▶ DecodeEngine(s)  │
│        owns Dongle A                          DMR/P25/NXDN…     │
└───────────────▲───────────────────────────────-───────────────┘
                │ tune / retune  (UsbDongleManager)
┌───────────────┴───────────────────────────────────────────────┐
│                        Radio Layer                             │
│   Dongle A (control)        Dongle B (voice follower)          │
│   USB-OTG → RTL2832U        USB-OTG → RTL2832U                 │
│            via powered OTG hub + Android USB Host API           │
└────────────────────────────────────────────────────────────-──┘
```

## Radio layer — RTL-SDR over USB-OTG

Android can't use `librtlsdr` directly (no root, no raw libusb). The established
path is the **Android USB Host API** plus a port of the RTL-SDR driver:

- The app declares `android.hardware.usb.host` and registers a
  `USB_DEVICE_ATTACHED` intent filter scoped to RTL2832U VID/PIDs
  (`res/xml/usb_device_filter.xml`).
- On attach, Android grants a `UsbDeviceConnection`; the driver layer
  (based on the open-source `rtl_tcp_andro` / Martin Marinov driver) configures
  the tuner and streams IQ over a bulk endpoint.
- **Two dongles** are distinguished by **serial number** (set once with
  `rtl_eeprom`), so `UsbDongleManager` can deterministically assign the
  **control** and **voice** roles regardless of hub port order.

### Powered OTG hub notes
- A phone USB port can't power two dongles — a **powered** OTG hub is required.
- Some phones/ROMs disable USB host while charging; a hub with pass-through power
  or a Y-OTG cable helps. Document tested phones in the repo wiki.
- Per-device `UsbManager.requestPermission` is needed for each dongle the first
  time it's seen.

## Orchestration / decode layer

Identical responsibilities to the Mac build:

- **`TrunkController`** owns the control-channel dongle, decodes channel grants
  (talkgroup → voice frequency), and commands the voice dongle to retune. Emits a
  `TrunkEvent` stream (`CallStart`, `Decode`, `CallEnd`, `SpectrumFrame`, …).
- **`DecodeEngine`** — interface over the actual demod/vocoder. On Android the
  realistic options are:
  - A **native (NDK/C++)** DSP+vocoder pipeline compiled into the app (most
    self-contained; the long-term target).
  - Bridging an existing engine where licensing/portability allow.
  Start with analog/`multimon`-style modes (POCSAG/FLEX/APRS) to prove the IQ →
  decode → UI path end-to-end, then layer in digital voice (P25/DMR/NXDN).

Everything the UI consumes is a **`Flow<TrunkEvent>`** — that single seam is what
lets the app later point at a remote host instead of the on-device controller.

## Presentation layer — Jetpack Compose

- **Dashboard** screen: live active-call / talkgroup list, spectrum/waterfall,
  decoded-message feed, recordings, status.
- Unidirectional data flow: a `ViewModel` collects the `Flow<TrunkEvent>` into UI
  state; Compose renders it.
- Foreground **Service** hosts the radio + decode work so capture survives the UI
  going to background (with a persistent notification — required for long-running
  USB/audio work on modern Android).

## Data flow: following a trunked call (Android)

1. Dongle A decodes a channel grant → `TrunkController` emits `CallStart(tg, freq)`.
2. `UsbDongleManager` retunes Dongle B to `freq`; its `DecodeEngine` produces
   audio + metadata → `Decode` events.
3. Control channel signals release → `CallEnd`; Dongle B returns to idle.
4. The Compose dashboard renders each event live; audio optionally recorded to
   app storage.

## Module / package layout

```
android/
  app/
    src/main/
      AndroidManifest.xml
      res/xml/usb_device_filter.xml
      java/com/sdrdocuwhisper/
        MainActivity.kt
        SdrService.kt                 # foreground service host
        radio/                        # USB-OTG dongle management
          Dongle.kt, DongleRole.kt, UsbDongleManager.kt
        decode/                       # decode engine interface + stubs
          DecodeEngine.kt
        trunk/                        # trunk-tracking orchestration
          TrunkController.kt, TrunkEvent.kt
        ui/                           # Compose dashboard
          DashboardScreen.kt, DashboardViewModel.kt, theme/
```

## Open questions / roadmap

- Which RTL-SDR Android driver to vendor vs. depend on (license + maintenance).
- Native DSP/vocoder strategy (NDK pipeline scope, which vocoders are licensable).
- Audio routing (AudioTrack vs. Oboe) and low-latency follow.
- Background-execution & USB-permission UX across OEM ROMs.
- Recording format/retention shared with the Mac build.
- The remote-companion protocol (reuse the Mac IPC contract once defined).
