# Orchestration layer

The decode/orchestration layer from [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md):
it normalizes decode-engine output into JSON events for the SwiftUI dashboard.

This first slice implements the project's **encrypted-traffic policy**:

> Encrypted-traffic handling: **detect & skip, never attempt to break.**

## What's here

| Module | Responsibility |
|--------|----------------|
| `sdrdocuwhisper/encryption.py` | Detect & label encryption from the clear signalling — P25 ALGID/KID table, DMR privacy indicator. Unknown algorithms fail **safe** (treated as encrypted). |
| `sdrdocuwhisper/calls.py` | `CallTracker` + `Call` state machine. Captures call metadata from the clear control channel, flips to `🔒` on the first encrypted voice frame, and exposes `should_render_audio` so the vocoder is **skipped** for ciphertext. |
| `sdrdocuwhisper/events.py` | The `call-start` / `call-update` / `call-end` JSON IPC envelope the dashboard consumes. |

### Why we can show so much about an encrypted call

A trunked call *starts* as a channel grant on the **control channel**, which is
always unencrypted. So talkgroup, source radio ID, frequency, site, timestamp and
duration are all captured regardless of whether the **voice** is encrypted. Only
the audio payload is locked — and we never try to unlock it. There is no
practical way to recover AES-256/DES voice without the key, and attempting to
circumvent radio encryption is illegal in many jurisdictions; this layer is built
to respect that.

## Usage

```python
from sdrdocuwhisper import CallTracker

tracker = CallTracker(emit=lambda ev: socket.send(ev.to_json()))

# Trunk Controller decodes a clear channel grant (Dongle A):
tracker.on_channel_grant(talkgroup=1234, frequency_hz=851_012_500,
                         timestamp=t, source_radio_id=9001, site="Site 3")

# Voice engine (Dongle B) reports the superframe's encryption sync:
call = tracker.on_voice_frame(1234, algid=0x84, key_id=7, timestamp=t)
if call.should_render_audio:        # False for AES-256 -> skip the vocoder
    play(audio)

# Control channel sees the release:
tracker.on_channel_release(1234, timestamp=t2)   # emits call-end + duration
```

See [`demo.py`](demo.py) for an end-to-end clear-vs-encrypted walkthrough.

## Tests

Pure stdlib, no dependencies:

```bash
cd orchestration
python3 -m unittest discover -s tests -v
```
