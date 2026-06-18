package com.sdrdocuwhisper

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.compose.material3.MaterialTheme
import com.sdrdocuwhisper.ui.DashboardScreen
import com.sdrdocuwhisper.ui.DashboardViewModel

/**
 * Entry point. Hosts the Compose dashboard. The radio + decode work runs in
 * [SdrService] so capture survives the UI backgrounding; events flow from the
 * service into [DashboardViewModel].
 */
class MainActivity : ComponentActivity() {

    private val viewModel: DashboardViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // TODO: handle USB_DEVICE_ATTACHED intent -> start SdrService with the device.
        setContent {
            MaterialTheme {
                DashboardScreen(viewModel)
            }
        }
    }
}
