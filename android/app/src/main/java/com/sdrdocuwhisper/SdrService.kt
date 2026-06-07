package com.sdrdocuwhisper

import android.app.Service
import android.content.Intent
import android.os.IBinder

/**
 * Foreground service that hosts the radio + decode pipeline so capture survives
 * the UI going to background. Owns the [com.sdrdocuwhisper.radio.UsbDongleManager]
 * and [com.sdrdocuwhisper.trunk.TrunkController], and surfaces their event flow.
 *
 * TODO: promote to foreground with a persistent notification (required for
 * long-running connectedDevice work), construct the dongle manager + controller,
 * and expose the TrunkEvent flow to bound clients / the ViewModel.
 */
class SdrService : Service() {

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        // startForeground(...); manager.discover(); TrunkController(dongles).start()
        return START_STICKY
    }
}
