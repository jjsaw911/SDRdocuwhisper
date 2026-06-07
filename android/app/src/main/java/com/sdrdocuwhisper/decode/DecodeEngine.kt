package com.sdrdocuwhisper.decode

import com.sdrdocuwhisper.trunk.TrunkEvent
import kotlinx.coroutines.flow.Flow

/**
 * Turns a dongle's IQ stream into decoded events.
 *
 * Implementations wrap the actual demod/vocoder pipeline. The first target is
 * an analog/`multimon`-style path (POCSAG / FLEX / APRS) to prove IQ -> decode
 * -> UI end to end; digital voice (P25 / DMR / NXDN) follows via a native
 * (NDK) DSP+vocoder pipeline.
 */
interface DecodeEngine {

    /** Modes this engine can decode (e.g. "P25P1", "DMR", "POCSAG"). */
    val supportedModes: Set<String>

    /**
     * Begin decoding the dongle currently tuned to [frequencyHz].
     * Emits [TrunkEvent]s (decodes, audio metadata, spectrum frames).
     */
    fun decode(frequencyHz: Long): Flow<TrunkEvent>

    fun stop()
}
