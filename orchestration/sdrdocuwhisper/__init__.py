"""SDRdocuwhisper orchestration layer.

This package is the decode/orchestration layer described in
``docs/ARCHITECTURE.md``: it turns the output of the decode engines
(SDRTrunk, dsd-fme, multimon-ng) into the normalized JSON events the
SwiftUI dashboard consumes over local IPC.

The pieces exposed here implement the project's encrypted-traffic policy:

    Encrypted-traffic handling: detect & skip, never attempt to break.

Concretely that means we *detect* encryption from the unencrypted signalling
(P25 ALGID/KID, DMR privacy indicator), *label* the call, *capture the
surrounding metadata* (talkgroup, source radio, frequency, site, duration)
which all rides on the clear control channel, and *skip* feeding ciphertext
to a vocoder. We never attempt to recover keys or break the cipher.
"""

from .encryption import (
    EncryptionStatus,
    P25_ALGORITHMS,
    classify_p25,
    classify_dmr,
)
from .calls import Call, CallState, CallTracker
from .events import Event

__all__ = [
    "EncryptionStatus",
    "P25_ALGORITHMS",
    "classify_p25",
    "classify_dmr",
    "Call",
    "CallState",
    "CallTracker",
    "Event",
]
