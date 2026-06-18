package com.sdrdocuwhisper.ui

import androidx.lifecycle.ViewModel
import com.sdrdocuwhisper.trunk.TrunkEvent
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

/** Immutable UI state the dashboard renders. */
data class DashboardState(
    val status: String = "Idle",
    val activeCalls: List<TrunkEvent.CallStart> = emptyList(),
    val messages: List<String> = emptyList(),
)

/**
 * Collects the [TrunkEvent] stream into [DashboardState].
 *
 * Wire the controller's `events` flow into [onEvent] (e.g. from [com.sdrdocuwhisper.SdrService]).
 * The UI stays decoupled from where events originate — local or, later, remote.
 */
class DashboardViewModel : ViewModel() {

    private val _state = MutableStateFlow(DashboardState())
    val state: StateFlow<DashboardState> = _state.asStateFlow()

    fun onEvent(event: TrunkEvent) {
        _state.update { current ->
            when (event) {
                is TrunkEvent.CallStart ->
                    current.copy(activeCalls = current.activeCalls + event)

                is TrunkEvent.CallEnd ->
                    current.copy(
                        activeCalls = current.activeCalls.filterNot { it.talkgroup == event.talkgroup },
                    )

                is TrunkEvent.Decode ->
                    current.copy(
                        messages = (current.messages + (event.text ?: "[${event.mode}]")).takeLast(200),
                    )

                is TrunkEvent.Status -> current.copy(status = event.message)
                is TrunkEvent.SpectrumFrame -> current // handled by a spectrum view
            }
        }
    }
}
