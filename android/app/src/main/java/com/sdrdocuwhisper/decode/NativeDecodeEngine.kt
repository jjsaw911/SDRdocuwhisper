package com.sdrdocuwhisper.decode

import com.sdrdocuwhisper.trunk.TrunkEvent
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import java.nio.ByteBuffer
import java.nio.ShortBuffer

/**
 * [DecodeEngine] backed by the native dsd-fme + mbelib pipeline over JNI.
 *
 * Reuses the same open-source decode lineage as the Mac build. dsd-fme handles
 * P25 / DMR / NXDN framing (and analog), mbelib handles the AMBE/IMBE vocoder —
 * all compiled into the app via the NDK (see `src/main/cpp/CMakeLists.txt`).
 * OP25 is intentionally not used on Android (GNU Radio dependency); dsd-fme
 * covers P25 here.
 */
class NativeDecodeEngine(private val mode: String) : DecodeEngine {

    override val supportedModes: Set<String> =
        setOf("P25P1", "P25P2", "DMR", "NXDN", "POCSAG", "FLEX")

    private var session: Long = 0

    override fun decode(frequencyHz: Long): Flow<TrunkEvent> = flow {
        session = nativeInit(mode)
        // TODO: pull IQ from the tuned Dongle, nativeFeed() it, emit decoded
        //  audio metadata + text as TrunkEvent.Decode.
    }

    override fun stop() {
        if (session != 0L) {
            nativeRelease(session)
            session = 0
        }
    }

    // --- JNI ---
    private external fun nativeInit(mode: String): Long
    private external fun nativeFeed(session: Long, inBuf: ByteBuffer, inLen: Int, outPcm: ShortBuffer): Int
    private external fun nativeRelease(session: Long)

    companion object {
        init {
            System.loadLibrary("sdrdecode")
        }
    }
}
