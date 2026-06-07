package com.sdrdocuwhisper.radio

/**
 * A single RTL-SDR dongle reachable over USB-OTG.
 *
 * Wraps the open RTL-SDR Android driver (based on rtl_tcp_andro / Martin
 * Marinov). This is the seam the rest of the app tunes and reads IQ through;
 * the concrete USB/driver wiring is filled in alongside the driver dependency.
 */
interface Dongle {
    /** EEPROM serial used to bind a [DongleRole]. Set once with `rtl_eeprom`. */
    val serial: String

    val role: DongleRole

    /** Open the device and start streaming. */
    suspend fun open()

    /** Retune the dongle's center frequency (Hz). */
    suspend fun tune(frequencyHz: Long)

    /** Apply PPM frequency correction for drift. */
    fun setFrequencyCorrection(ppm: Int)

    /** Stop streaming and release the USB connection. */
    fun close()
}
