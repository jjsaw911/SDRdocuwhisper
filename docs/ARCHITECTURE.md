# Architecture

SDRdocuwhisper is split into three layers: a **radio layer** (the dongles and
their drivers), a **decode/orchestration layer** (the engines that turn IQ into
data + the logic that coordinates two dongles for trunk tracking), and a
**presentation layer** (the SwiftUI dashboard).

```
┌──────────────────────────────────────────────────────────────┐
│                     SwiftUI Dashboard (macOS)                  │
│   talkgroups · waterfall · decoded messages · recordings · log │
└───────────────▲──────────────────────────────────────────────-┘
                │  local IPC  (WebSocket / Unix socket / JSON)
┌───────────────┴───────────────────────────────────────────────┐
│                  Orchestration / Decode Layer                  │
│                                                                │
│   ┌─────────────────┐        ┌──────────────────────────────┐ │
│   │ Trunk Controller│ grants │  Decode engines               │ │
│   │  (control-plane │───────▶│  • SDRTrunk (P25/DMR/NXDN)    │ │
│   │   follower)     │        │  • dsd-fme                    │ │
│   └────────▲────────┘        │  • multimon-ng (POCSAG/FLEX…) │ │
│            │                 └──────────────────────────────┘ │
└────────────┼───────────────────────────────────────────────-─-┘
             │ tune / retune
┌────────────┴───────────────────────────────────────────────-──┐
│                        Radio Layer                             │
│   Dongle A (control channel)      Dongle B (voice follower)    │
│   librtlsdr / SoapySDR            librtlsdr / SoapySDR         │
└────────────────────────────────────────────────────────────-──┘
```

## Components

### Radio layer
- **Two RTL-SDR dongles**, each addressed by serial number so the app can tell
  them apart deterministically (set serials with `rtl_eeprom -s`).
- Accessed via **`librtlsdr`** directly or through **SoapySDR** for a
  hardware-agnostic interface (keeps the door open for HackRF/Airspy later).

### Decode / orchestration layer
This is where the trunk-tracking logic lives.

- **Trunk Controller** — owns Dongle A, decodes the control channel, parses
  channel-grant messages (which talkgroup → which voice frequency), and commands
  Dongle B to retune to the active voice channel. Maintains the live system state
  (active calls, talkgroup aliases, site info).
- **Decode engines** — external, battle-tested tools rather than re-implementing
  vocoders:
  - **SDRTrunk** — primary engine for P25 Phase 1/2, DMR, NXDN trunking. Runs on
    macOS (JVM), has its own channel/trunk management we can drive or mirror.
  - **dsd-fme** — secondary/standalone digital-voice decoder.
  - **multimon-ng** — POCSAG, FLEX, ACARS, APRS and other analog/paging modes.

> **macOS note:** OP25 is Linux-first and awkward to build on macOS. The pragmatic
> macOS path leans on **SDRTrunk** (cross-platform JVM) as the trunking workhorse,
> with `dsd-fme` and `multimon-ng` (both Homebrew-buildable) filling gaps. OP25
> remains a roadmap option for users who want it.

### Presentation layer
- **Native SwiftUI app** — the "dashboard for everything SDR":
  - Live **talkgroup / active-call** view with aliases.
  - **Waterfall / spectrum** display.
  - **Decoded message** stream (paging, ACARS, etc.).
  - **Recording** browser and playback.
  - System / site status, signal metrics, and logs.
- Talks to the orchestration layer over **local IPC** — a WebSocket or Unix-domain
  socket carrying JSON events (call-start, call-end, decode, spectrum frame). This
  keeps the UI decoupled from the decode processes, so engines can crash/restart
  without taking the dashboard down.

## Data flow: following a trunked call

1. Dongle A decodes a **channel grant**: "Talkgroup 1234 → 851.0125 MHz".
2. Trunk Controller emits a `call-start` event and tunes **Dongle B** to 851.0125.
3. Dongle B's decode engine produces audio + metadata; orchestration emits
   `decode` / audio events.
4. On the control channel seeing the channel release, Trunk Controller emits
   `call-end` and returns Dongle B to idle.
5. The SwiftUI dashboard renders each event live and (optionally) records audio.

## Design principles

- **Don't reinvent vocoders/decoders** — orchestrate proven open-source engines.
- **Hardware-agnostic where cheap** — prefer SoapySDR so non-RTL hardware can slot
  in later.
- **Process isolation** — decode engines run as separate processes behind a stable
  IPC contract; a crashing engine never takes down the dashboard.
- **macOS-native UX** — the dashboard is a first-class SwiftUI app, not a
  webview-in-a-window.

## Open questions / roadmap

- Exact IPC contract (WebSocket vs. Unix socket; message schema).
- Whether to embed/drive SDRTrunk or mirror its decode pipeline natively.
- Encrypted-traffic handling (detect & skip, never attempt to break) —
  implemented in the [orchestration layer](../orchestration/README.md):
  encryption is detected from the clear signalling (P25 ALGID/KID, DMR privacy
  indicator), the call is labelled `🔒` with full metadata captured from the
  control channel, and the vocoder is skipped for ciphertext.
- Recording format, retention, and metadata indexing.
- OP25 as an optional engine for P25 die-hards.
