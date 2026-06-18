package com.sdrdocuwhisper.trunk

/**
 * The single event vocabulary the UI consumes.
 *
 * Everything the dashboard renders arrives as a [TrunkEvent] over a Flow. That
 * one seam is what lets the app later subscribe to a *remote* host (the Mac
 * build) instead of the on-device controller without changing the UI.
 */
sealed interface TrunkEvent {

    /** A talkgroup was granted a voice channel; the follower is retuning. */
    data class CallStart(
        val talkgroup: Long,
        val frequencyHz: Long,
        val alias: String? = null,
    ) : TrunkEvent

    /** Decoded payload from the active voice/data channel. */
    data class Decode(
        val talkgroup: Long,
        val mode: String,
        val text: String? = null,
    ) : TrunkEvent

    /** The active call ended; the follower returns to idle. */
    data class CallEnd(val talkgroup: Long) : TrunkEvent

    /** A spectrum/waterfall frame for display (magnitudes per bin). */
    data class SpectrumFrame(
        val centerHz: Long,
        val bins: FloatArray,
    ) : TrunkEvent

    /** Control-channel / site status change. */
    data class Status(val message: String) : TrunkEvent
}
