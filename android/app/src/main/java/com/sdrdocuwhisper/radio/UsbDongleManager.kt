package com.sdrdocuwhisper.radio

import android.content.Context
import android.hardware.usb.UsbManager

/**
 * Discovers RTL-SDR dongles on the USB-OTG bus and assigns them roles.
 *
 * Enumerates attached RTL2832U devices via the Android USB Host API, requests
 * per-device permission, and maps serials to [DongleRole]s so the
 * [com.sdrdocuwhisper.trunk.TrunkController] always knows which dongle is the
 * control channel and which is the voice follower.
 *
 * A powered OTG hub is required: a phone port cannot power two dongles.
 */
class UsbDongleManager(context: Context) {

    private val usbManager =
        context.getSystemService(Context.USB_SERVICE) as UsbManager

    /** Serial -> intended role. Configured by the user in settings. */
    private val roleBindings: MutableMap<String, DongleRole> = mutableMapOf()

    fun bindRole(serial: String, role: DongleRole) {
        roleBindings[serial] = role
    }

    /**
     * Enumerate attached RTL-SDR dongles and return them wired to their roles.
     *
     * TODO: open each [android.hardware.usb.UsbDevice], request permission,
     * construct the driver-backed [Dongle], and skip non-RTL devices.
     */
    fun discover(): List<Dongle> {
        // usbManager.deviceList -> filter RTL2832U VID/PID -> request permission
        // -> wrap in driver-backed Dongle bound to roleBindings[serial].
        return emptyList()
    }
}
