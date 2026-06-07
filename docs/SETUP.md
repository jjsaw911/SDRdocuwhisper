# macOS Setup

These steps install the SDR toolchain SDRdocuwhisper drives. Tested target is a
modern macOS (Apple Silicon or Intel) with [Homebrew](https://brew.sh).

## 1. Install drivers and decode tools

```bash
# RTL-SDR drivers + a hardware-agnostic layer
brew install librtlsdr soapysdr soapyrtlsdr

# Analog / paging decoder
brew install multimon-ng

# Java runtime for SDRTrunk (trunking workhorse)
brew install temurin   # or: brew install openjdk
```

`dsd-fme` is built from source — see its upstream README. SDRTrunk is distributed
as a release from its project page.

## 2. Verify the dongles

Plug in both RTL-SDR dongles (a powered USB hub helps) and confirm macOS sees
them:

```bash
rtl_test -t        # exercises the first device
SoapySDRUtil --find # lists all SDR devices SoapySDR can see
```

## 3. Give each dongle a unique serial

So the app can deterministically assign **control** vs **voice** roles, set a
distinct serial on each dongle (do this one at a time, with only one plugged in):

```bash
rtl_eeprom -s 00000001   # control-channel dongle
# then swap dongles:
rtl_eeprom -s 00000002   # voice-follower dongle
```

Re-plug both and confirm:

```bash
rtl_test           # should list serials 00000001 and 00000002
```

## 4. Frequency calibration (recommended)

RTL2832U dongles drift, especially non-TCXO units. Determine your PPM correction
(e.g. with `rtl_test -p` against a known signal) and record it — the app uses it
to keep the control-channel lock stable.

## Troubleshooting

- **Only one dongle shows up:** insufficient USB power — use a powered hub.
- **`usb_open error -3` / device busy:** another SDR app (or a stale process) holds
  the device. Quit other SDR software; unplug/replug if needed.
- **Frequent control-channel drops:** PPM uncalibrated or a non-TCXO dongle warming
  up. Let it warm up ~10 min and re-check PPM.
