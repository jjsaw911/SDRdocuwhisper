package com.sdrdocuwhisper.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Card
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle

/**
 * The "dashboard for everything SDR": live active calls, decoded messages,
 * and status. Spectrum/waterfall and recordings come next.
 */
@Composable
fun DashboardScreen(viewModel: DashboardViewModel) {
    val state by viewModel.state.collectAsStateWithLifecycle()

    Scaffold { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Text("SDRdocuwhisper", style = MaterialTheme.typography.headlineSmall)
            Text("Status: ${state.status}", style = MaterialTheme.typography.bodyMedium)

            HorizontalDivider()

            Text("Active calls", fontWeight = FontWeight.Bold)
            if (state.activeCalls.isEmpty()) {
                Text("None", style = MaterialTheme.typography.bodySmall)
            } else {
                state.activeCalls.forEach { call ->
                    Card {
                        Text(
                            "TG ${call.alias ?: call.talkgroup}  ·  " +
                                "%.4f MHz".format(call.frequencyHz / 1_000_000.0),
                            modifier = Modifier.padding(12.dp),
                        )
                    }
                }
            }

            HorizontalDivider()

            Text("Decoded messages", fontWeight = FontWeight.Bold)
            LazyColumn(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                items(state.messages.asReversed()) { msg ->
                    Text(msg, style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
