"""Encryption detection for digital voice modes.

We never try to *break* encryption. This module exists purely to **detect and
label** it from the unencrypted signalling that every system broadcasts in the
clear, so the dashboard can show a ``🔒`` call, capture its metadata, and the
orchestrator can skip handing ciphertext to a vocoder.

P25 carries an Algorithm ID (ALGID) and Key ID (KID) in the clear inside each
voice superframe's Encryption Sync (the ESS, present in P25 Phase 1 LDU2 and the
Phase 2 equivalent). ALGID ``0x80`` means "clear" / unencrypted; any other value
names a cipher whose payload we cannot — and by policy will not — decode.

The ALGID values below are the registered TIA-102 algorithm identifiers, matching
what SDRTrunk / OP25 / dsd-fme report.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


# P25 unencrypted/clear marker. Anything else in the ALGID field is a cipher.
P25_CLEAR_ALGID = 0x80


# Registered TIA-102 P25 algorithm IDs. ``name`` is the human label the dashboard
# shows; ``encrypted`` is False only for the clear marker.
@dataclass(frozen=True)
class Algorithm:
    algid: int
    name: str
    encrypted: bool


P25_ALGORITHMS: dict[int, Algorithm] = {
    0x80: Algorithm(0x80, "Unencrypted (clear)", False),
    0x81: Algorithm(0x81, "DES-OFB (DES-56)", True),
    0x83: Algorithm(0x83, "Triple DES (3-key)", True),
    0x84: Algorithm(0x84, "AES-256", True),
    0x85: Algorithm(0x85, "AES-128", True),
    0x9F: Algorithm(0x9F, "DES-XL", True),
    0xAA: Algorithm(0xAA, "ADP / RC4 (40-bit)", True),
    # Type-1 (government) suite — identified, never touched.
    0x00: Algorithm(0x00, "ACCORDION 1.3", True),
    0x01: Algorithm(0x01, "BATON (auto/even)", True),
    0x02: Algorithm(0x02, "FIREFLY Type 1", True),
    0x03: Algorithm(0x03, "MAYFLY Type 1", True),
    0x04: Algorithm(0x04, "SAVILLE", True),
    0x41: Algorithm(0x41, "BATON (auto/odd)", True),
}


@dataclass(frozen=True)
class EncryptionStatus:
    """The detected encryption state of a call, ready to attach to an event.

    ``encrypted`` drives both the dashboard ``🔒`` badge and the orchestrator's
    decision to skip the vocoder. ``key_id`` is informational only — it lets a
    user with lawful access recognise which key a transmission *would* need; it
    never enables decoding here.
    """

    encrypted: bool
    mode: str  # "P25", "DMR", ...
    algorithm: str = "Unencrypted (clear)"
    algorithm_id: Optional[int] = None
    key_id: Optional[int] = None
    note: str = ""

    @property
    def badge(self) -> str:
        return "🔒" if self.encrypted else "🔓"

    def to_dict(self) -> dict:
        return {
            "encrypted": self.encrypted,
            "mode": self.mode,
            "algorithm": self.algorithm,
            "algorithmId": self.algorithm_id,
            "keyId": self.key_id,
            "badge": self.badge,
            "note": self.note,
        }


# A single clear status object we can reuse before any voice frame is seen.
def clear_status(mode: str) -> EncryptionStatus:
    return EncryptionStatus(
        encrypted=False,
        mode=mode,
        algorithm="Unencrypted (clear)",
        algorithm_id=P25_CLEAR_ALGID if mode == "P25" else None,
    )


def classify_p25(algid: int, key_id: Optional[int] = None) -> EncryptionStatus:
    """Classify a P25 call from its ALGID/KID.

    ``algid`` comes straight from the Encryption Sync that decode engines expose.
    Unknown (unregistered) ALGIDs are treated as encrypted — we fail safe toward
    "do not attempt to decode" rather than assume clear.
    """

    algo = P25_ALGORITHMS.get(algid)
    if algo is None:
        return EncryptionStatus(
            encrypted=True,
            mode="P25",
            algorithm=f"Unknown ALGID 0x{algid:02X}",
            algorithm_id=algid,
            key_id=key_id,
            note="Unregistered algorithm ID; treated as encrypted (fail-safe).",
        )

    if not algo.encrypted:
        return clear_status("P25")

    return EncryptionStatus(
        encrypted=True,
        mode="P25",
        algorithm=algo.name,
        algorithm_id=algid,
        key_id=key_id,
        note="Encrypted voice; audio skipped by policy (detect & skip, never break).",
    )


def classify_dmr(privacy: bool, scheme: Optional[str] = None,
                 key_id: Optional[int] = None) -> EncryptionStatus:
    """Classify a DMR call.

    DMR does not advertise a standardized algorithm ID over the air the way P25
    does; engines surface a Privacy Indicator (PI) bit and, where known, a vendor
    scheme name (Basic/Enhanced Privacy, AES). We record whatever the engine
    gives us and, as with P25, never attempt to decode the payload.
    """

    if not privacy:
        return clear_status("DMR")

    return EncryptionStatus(
        encrypted=True,
        mode="DMR",
        algorithm=scheme or "DMR privacy (scheme unknown)",
        key_id=key_id,
        note="Encrypted voice; audio skipped by policy (detect & skip, never break).",
    )
