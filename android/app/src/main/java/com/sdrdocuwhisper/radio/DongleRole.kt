package com.sdrdocuwhisper.radio

/**
 * The role a physical dongle plays in trunk tracking.
 *
 * In a two-dongle setup one stays on the control channel while the other
 * follows granted voice channels. Roles are bound to dongle serial numbers so
 * assignment is deterministic regardless of USB hub port order.
 */
enum class DongleRole {
    /** Parks on the control channel and decodes channel grants. */
    CONTROL,

    /** Retunes on demand to the active voice frequency. */
    VOICE,
}
