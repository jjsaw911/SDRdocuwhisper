import unittest

from sdrdocuwhisper.encryption import (
    P25_CLEAR_ALGID,
    classify_p25,
    classify_dmr,
)


class TestP25Classification(unittest.TestCase):
    def test_clear_algid_is_not_encrypted(self):
        status = classify_p25(P25_CLEAR_ALGID)
        self.assertFalse(status.encrypted)
        self.assertEqual(status.badge, "🔓")
        self.assertEqual(status.mode, "P25")

    def test_aes256_is_encrypted_and_labelled(self):
        status = classify_p25(0x84, key_id=0x1234)
        self.assertTrue(status.encrypted)
        self.assertEqual(status.algorithm, "AES-256")
        self.assertEqual(status.algorithm_id, 0x84)
        self.assertEqual(status.key_id, 0x1234)
        self.assertEqual(status.badge, "🔒")

    def test_known_ciphers_are_named(self):
        cases = {
            0x81: "DES-OFB (DES-56)",
            0x83: "Triple DES (3-key)",
            0x85: "AES-128",
            0xAA: "ADP / RC4 (40-bit)",
        }
        for algid, name in cases.items():
            with self.subTest(algid=algid):
                status = classify_p25(algid)
                self.assertTrue(status.encrypted)
                self.assertEqual(status.algorithm, name)

    def test_unknown_algid_fails_safe_to_encrypted(self):
        status = classify_p25(0x7E)
        self.assertTrue(status.encrypted)
        self.assertIn("Unknown ALGID 0x7E", status.algorithm)

    def test_status_serializes(self):
        d = classify_p25(0x84, key_id=5).to_dict()
        self.assertEqual(d["algorithm"], "AES-256")
        self.assertTrue(d["encrypted"])
        self.assertEqual(d["keyId"], 5)


class TestDMRClassification(unittest.TestCase):
    def test_no_privacy_is_clear(self):
        status = classify_dmr(privacy=False)
        self.assertFalse(status.encrypted)
        self.assertEqual(status.mode, "DMR")

    def test_privacy_with_known_scheme(self):
        status = classify_dmr(privacy=True, scheme="Enhanced Privacy (AES)")
        self.assertTrue(status.encrypted)
        self.assertEqual(status.algorithm, "Enhanced Privacy (AES)")

    def test_privacy_without_scheme(self):
        status = classify_dmr(privacy=True)
        self.assertTrue(status.encrypted)
        self.assertIn("scheme unknown", status.algorithm)


if __name__ == "__main__":
    unittest.main()
