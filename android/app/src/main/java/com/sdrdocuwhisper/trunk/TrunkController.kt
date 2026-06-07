package com.sdrdocuwhisper.trunk

import com.sdrdocuwhisper.radio.Dongle
import com.sdrdocuwhisper.radio.DongleRole
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.asSharedFlow

/**
 * The heart of trunk tracking.
 *
 * Owns the control-channel dongle, decodes channel-grant messages, and commands
 * the voice dongle to follow the active call. Publishes a single
 * [Flow]<[TrunkEvent]> the rest of the app subscribes to.
 */
class TrunkController(
    private val dongles: List<Dongle>,
) {
    private val _events = MutableSharedFlow<TrunkEvent>(extraBufferCapacity = 64)
    val events: Flow<TrunkEvent> = _events.asSharedFlow()

    private val control: Dongle? = dongles.firstOrNull { it.role == DongleRole.CONTROL }
    private val voice: Dongle? = dongles.firstOrNull { it.role == DongleRole.VOICE }

    /**
     * Start decoding the control channel and following granted calls.
     *
     * TODO: open dongles, decode the control channel, and on each grant tune
     * [voice] to the granted frequency, run its DecodeEngine, and emit
     * CallStart/Decode/CallEnd. Release [voice] to idle on channel release.
     */
    suspend fun start() {
        if (control == null || voice == null) {
            _events.emit(TrunkEvent.Status("Need a CONTROL and a VOICE dongle"))
            return
        }
        control.open()
        voice.open()
        _events.emit(TrunkEvent.Status("Trunk tracking started"))
        // control-channel decode loop -> onGrant(tg, freq) { voice.tune(freq); ... }
    }

    fun stop() {
        dongles.forEach { it.close() }
    }
}
