"""Call tracking with encryption-aware skip logic.

This is where the project's "detect & skip, never break" policy becomes
behaviour. A trunked call begins as a clear control-channel **channel grant**
(talkgroup -> voice frequency), which is always unencrypted, so we can always
capture the metadata. Once the voice follower (Dongle B) sees the first voice
frame, its Encryption Sync tells us whether the *audio* is encrypted.

``CallTracker`` ingests those observations and emits ``call-start`` /
``call-update`` / ``call-end`` events. Crucially it exposes
``should_render_audio`` so the orchestrator knows not to bother handing an
encrypted payload to a vocoder — we render nothing, but we still log the call.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional

from .encryption import EncryptionStatus, clear_status, classify_p25, classify_dmr
from .events import Event


class CallState(str, Enum):
    ACTIVE = "active"             # granted; encryption not yet observed
    ACTIVE_CLEAR = "active_clear"  # voice seen, unencrypted -> render audio
    ACTIVE_ENCRYPTED = "active_encrypted"  # voice seen, encrypted -> skip audio
    ENDED = "ended"


@dataclass
class Call:
    """One trunked call. Metadata fields all come from the clear control plane,
    so they are populated even when the audio itself is encrypted."""

    talkgroup: int
    frequency_hz: int
    started_at: float
    source_radio_id: Optional[int] = None
    site: Optional[str] = None
    alias: Optional[str] = None
    mode: str = "P25"
    encryption: EncryptionStatus = field(default=None)  # set in __post_init__
    state: CallState = CallState.ACTIVE
    ended_at: Optional[float] = None

    def __post_init__(self) -> None:
        if self.encryption is None:
            self.encryption = clear_status(self.mode)

    @property
    def should_render_audio(self) -> bool:
        """The orchestrator consults this before feeding Dongle B's payload to a
        vocoder. Encrypted -> never render. Unknown-yet -> render (clear until
        proven otherwise; the first encrypted frame flips it)."""
        return not self.encryption.encrypted

    @property
    def duration_s(self) -> Optional[float]:
        if self.ended_at is None:
            return None
        return round(self.ended_at - self.started_at, 3)

    def to_dict(self) -> dict:
        return {
            "talkgroup": self.talkgroup,
            "alias": self.alias,
            "frequencyHz": self.frequency_hz,
            "sourceRadioId": self.source_radio_id,
            "site": self.site,
            "mode": self.mode,
            "state": self.state.value,
            "shouldRenderAudio": self.should_render_audio,
            "startedAt": self.started_at,
            "endedAt": self.ended_at,
            "durationS": self.duration_s,
            "encryption": self.encryption.to_dict(),
        }


# An emitter is anything that takes a serialized Event (e.g. a socket writer).
Emitter = Callable[[Event], None]


class CallTracker:
    """Tracks active calls keyed by talkgroup and emits IPC events.

    Wire ``emit`` to your socket; the three ``on_*`` methods are driven by the
    Trunk Controller (control-channel grants/releases) and the voice decode
    engine (per-superframe encryption observations).
    """

    def __init__(self, emit: Optional[Emitter] = None) -> None:
        self._emit = emit or (lambda event: None)
        self.active: dict[int, Call] = {}

    # -- control plane (always clear) -------------------------------------
    def on_channel_grant(self, talkgroup: int, frequency_hz: int, timestamp: float,
                         source_radio_id: Optional[int] = None,
                         site: Optional[str] = None, alias: Optional[str] = None,
                         mode: str = "P25") -> Call:
        """A clear channel grant started a call. We know who/where/what TG
        immediately, regardless of whether the audio will be encrypted."""
        call = Call(
            talkgroup=talkgroup,
            frequency_hz=frequency_hz,
            started_at=timestamp,
            source_radio_id=source_radio_id,
            site=site,
            alias=alias,
            mode=mode,
        )
        self.active[talkgroup] = call
        self._emit(Event("call-start", timestamp, call.to_dict()))
        return call

    # -- voice plane (may be encrypted) -----------------------------------
    def on_voice_frame(self, talkgroup: int, *, algid: Optional[int] = None,
                       key_id: Optional[int] = None, dmr_privacy: Optional[bool] = None,
                       dmr_scheme: Optional[str] = None,
                       timestamp: float = 0.0) -> Optional[Call]:
        """A decoded voice superframe revealed the encryption state. Emits a
        ``call-update`` only when the state actually changes, so a long clear or
        long encrypted call does not spam the dashboard."""
        call = self.active.get(talkgroup)
        if call is None:
            return None

        if call.mode == "DMR" or dmr_privacy is not None:
            status = classify_dmr(bool(dmr_privacy), scheme=dmr_scheme, key_id=key_id)
        else:
            if algid is None:
                return call  # nothing new to classify
            status = classify_p25(algid, key_id=key_id)

        new_state = (CallState.ACTIVE_ENCRYPTED if status.encrypted
                     else CallState.ACTIVE_CLEAR)
        if call.state == new_state and call.encryption == status:
            return call  # no change; stay quiet

        call.encryption = status
        call.state = new_state
        self._emit(Event("call-update", timestamp, call.to_dict()))
        return call

    # -- control plane teardown -------------------------------------------
    def on_channel_release(self, talkgroup: int, timestamp: float) -> Optional[Call]:
        call = self.active.pop(talkgroup, None)
        if call is None:
            return None
        call.state = CallState.ENDED
        call.ended_at = timestamp
        self._emit(Event("call-end", timestamp, call.to_dict()))
        return call
