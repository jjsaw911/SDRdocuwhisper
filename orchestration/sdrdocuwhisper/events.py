"""IPC event envelope.

The orchestration layer talks to the SwiftUI dashboard over a local socket
carrying JSON events (see ``docs/ARCHITECTURE.md``). This is the thin, stable
envelope: a ``type`` discriminator, a timestamp, and a ``data`` payload. Keeping
it boring keeps the UI decoupled from the decode processes.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Event:
    type: str  # "call-start" | "call-update" | "call-end"
    timestamp: float
    data: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"type": self.type, "timestamp": self.timestamp, "data": self.data}

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), separators=(",", ":"), sort_keys=True)
