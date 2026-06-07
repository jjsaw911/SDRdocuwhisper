import unittest

from sdrdocuwhisper.calls import CallTracker, CallState
from sdrdocuwhisper.events import Event


class TestCallTracker(unittest.TestCase):
    def setUp(self):
        self.events: list[Event] = []
        self.tracker = CallTracker(emit=self.events.append)

    def test_grant_captures_metadata_and_emits_call_start(self):
        call = self.tracker.on_channel_grant(
            talkgroup=1234, frequency_hz=851_012_500, timestamp=100.0,
            source_radio_id=9001, site="Site 3", alias="Dispatch",
        )
        self.assertEqual(call.state, CallState.ACTIVE)
        self.assertEqual(call.source_radio_id, 9001)
        # Audio renders until proven encrypted.
        self.assertTrue(call.should_render_audio)
        self.assertEqual(len(self.events), 1)
        self.assertEqual(self.events[0].type, "call-start")

    def test_clear_voice_frame_marks_clear_and_renders(self):
        self.tracker.on_channel_grant(1234, 851_012_500, 100.0)
        call = self.tracker.on_voice_frame(1234, algid=0x80, timestamp=100.5)
        self.assertEqual(call.state, CallState.ACTIVE_CLEAR)
        self.assertTrue(call.should_render_audio)
        self.assertEqual(self.events[-1].type, "call-update")

    def test_encrypted_voice_frame_skips_audio(self):
        self.tracker.on_channel_grant(1234, 851_012_500, 100.0)
        call = self.tracker.on_voice_frame(1234, algid=0x84, key_id=7, timestamp=100.5)
        self.assertEqual(call.state, CallState.ACTIVE_ENCRYPTED)
        self.assertFalse(call.should_render_audio)  # the whole point
        self.assertTrue(call.encryption.encrypted)
        self.assertEqual(call.encryption.algorithm, "AES-256")
        # metadata still fully intact despite encrypted audio
        self.assertEqual(call.talkgroup, 1234)
        self.assertEqual(call.frequency_hz, 851_012_500)

    def test_repeated_same_state_frames_do_not_spam_events(self):
        self.tracker.on_channel_grant(1234, 851_012_500, 100.0)
        self.tracker.on_voice_frame(1234, algid=0x84, timestamp=100.5)
        before = len(self.events)
        # many more encrypted frames of the same call
        for t in range(1, 20):
            self.tracker.on_voice_frame(1234, algid=0x84, timestamp=100.5 + t * 0.02)
        self.assertEqual(len(self.events), before)  # no extra updates

    def test_release_emits_call_end_with_duration(self):
        self.tracker.on_channel_grant(1234, 851_012_500, 100.0)
        call = self.tracker.on_channel_release(1234, timestamp=104.2)
        self.assertEqual(call.state, CallState.ENDED)
        self.assertAlmostEqual(call.duration_s, 4.2)
        self.assertEqual(self.events[-1].type, "call-end")
        self.assertNotIn(1234, self.tracker.active)

    def test_dmr_encrypted_call(self):
        self.tracker.on_channel_grant(50, 451_000_000, 0.0, mode="DMR")
        call = self.tracker.on_voice_frame(
            50, dmr_privacy=True, dmr_scheme="Enhanced Privacy (AES)", timestamp=1.0)
        self.assertEqual(call.state, CallState.ACTIVE_ENCRYPTED)
        self.assertFalse(call.should_render_audio)

    def test_voice_frame_for_unknown_talkgroup_is_ignored(self):
        self.assertIsNone(self.tracker.on_voice_frame(999, algid=0x84))

    def test_event_json_roundtrip(self):
        self.tracker.on_channel_grant(1234, 851_012_500, 100.0)
        js = self.events[0].to_json()
        self.assertIn('"type":"call-start"', js)
        self.assertIn('"talkgroup":1234', js)


if __name__ == "__main__":
    unittest.main()
