# SDRdocuwhisper

> Turn a MacBook + two RTL-SDR dongles into a full digital-mode and trunk-tracking
> receiver, with a native SwiftUI dashboard for everything SDR.

SDRdocuwhisper is an open-source SDR platform focused on **trunked radio
decoding** on macOS. Two RTL-SDR dongles work as a pair — one parks on the
**control channel**, the other follows **voice channels** — so you can track
talkgroups across a trunked system in real time. Alongside trunking it decodes a
broad set of digital and analog modes, and surfaces all of it in a single native
macOS dashboard.

## Why two dongles?

Trunked radio systems don't keep a conversation on one frequency. A **control
channel** continuously broadcasts which talkgroup is active on which **voice
frequency**. To actually follow a conversation you need to:

1. **Dongle A** — stay locked on the control channel and decode the channel-grant
   messages.
2. **Dongle B** — retune on demand to the granted voice frequency and decode the
   audio.

One dongle can do "scanner-style" trunk tracking by hopping back and forth, but
you drop the start of transmissions. Two dongles give you gap-free,
control-plus-voice tracking — the heart of this project.

## Supported modes

| Category            | Modes                                   | Toolchain |
|---------------------|-----------------------------------------|-----------|
| **Trunking (P25)**  | P25 Phase 1 & Phase 2                    | SDRTrunk / OP25 |
| **Trunking (other)**| DMR (Tier II/III), NXDN                  | SDRTrunk / dsd-fme |
| **Analog / paging** | POCSAG, FLEX, ACARS, APRS, analog FM    | multimon-ng |
| **Roadmap**         | Broad coverage — see [ARCHITECTURE](docs/ARCHITECTURE.md) | — |

## Hardware

- 2× **RTL-SDR (RTL2832U)** dongles — ideally an RTL-SDR Blog V4 or equivalent
  with a TCXO for frequency stability.
- A powered USB hub is recommended (two dongles + a Mac port can be marginal).
- An antenna appropriate for your target band (700/800 MHz for most public-safety
  trunks, VHF/UHF for others).

## Software stack

- **macOS front end:** native **SwiftUI** app — the "dashboard for everything SDR".
- **Decode engines:** SDRTrunk (P25/DMR/NXDN trunking), dsd-fme, multimon-ng.
- **Drivers:** `librtlsdr` / SoapySDR via Homebrew.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how the pieces fit together
and [docs/SETUP.md](docs/SETUP.md) for installing the toolchain on macOS.

## Status

Early development. The vision and architecture are documented; implementation is
in progress.

## License

TBD (open source — see issue tracker).
