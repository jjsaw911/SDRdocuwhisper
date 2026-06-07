"""End-to-end demo: a clear call and an encrypted call through the tracker.

Run from the orchestration/ directory:

    python3 demo.py

It prints the JSON IPC events the SwiftUI dashboard would receive, showing that
an encrypted call still yields full metadata while its audio is skipped.
"""

from sdrdocuwhisper import CallTracker


def main() -> None:
    def show(event):
        d = event.data
        enc = d["encryption"]
        print(f"{event.type:11s} TG {d['talkgroup']:>5} "
              f"{enc['badge']} {enc['algorithm']:<24} "
              f"render_audio={d['shouldRenderAudio']}")

    tracker = CallTracker(emit=show)

    print("--- Clear P25 call ---")
    tracker.on_channel_grant(talkgroup=1234, frequency_hz=851_012_500,
                             timestamp=0.0, source_radio_id=9001, site="Site 3")
    tracker.on_voice_frame(1234, algid=0x80, timestamp=0.5)        # clear
    tracker.on_channel_release(1234, timestamp=3.4)

    print("\n--- Encrypted (AES-256) P25 call: detected, labelled, skipped ---")
    tracker.on_channel_grant(talkgroup=5678, frequency_hz=851_037_500,
                             timestamp=4.0, source_radio_id=9002, site="Site 3")
    tracker.on_voice_frame(5678, algid=0x84, key_id=0x1A, timestamp=4.5)  # AES-256
    tracker.on_channel_release(5678, timestamp=9.1)


if __name__ == "__main__":
    main()
