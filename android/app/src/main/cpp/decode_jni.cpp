// JNI bridge between the Kotlin DecodeEngine and the native decode pipeline
// (dsd-fme framing/decode + mbelib vocoder).
//
// The flow: Kotlin feeds raw IQ (or baseband audio) buffers down here; the
// native side runs dsd-fme's demod/framing, hands voice frames to mbelib, and
// returns decoded PCM + metadata back up. Stubs below mark the integration
// points; wire them to the vendored sources (see CMakeLists.txt).

#include <jni.h>
#include <android/log.h>
#include <cstdint>

#define LOG_TAG "sdrdecode"
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, LOG_TAG, __VA_ARGS__)

extern "C" {

// Initialize a decode session for the given mode (e.g. "P25P1", "DMR", "NXDN").
// Returns an opaque session handle, or 0 on failure.
JNIEXPORT jlong JNICALL
Java_com_sdrdocuwhisper_decode_NativeDecodeEngine_nativeInit(
        JNIEnv *env, jobject /*thiz*/, jstring mode) {
    const char *modeStr = env->GetStringUTFChars(mode, nullptr);
    LOGI("nativeInit mode=%s", modeStr);
    env->ReleaseStringUTFChars(mode, modeStr);
    // TODO: allocate a dsd-fme + mbelib decode context for `mode`.
    return 0;
}

// Feed a chunk of samples into the decoder. Returns number of PCM samples
// produced into `outPcm` (a direct ShortBuffer), 0 if none yet.
JNIEXPORT jint JNICALL
Java_com_sdrdocuwhisper_decode_NativeDecodeEngine_nativeFeed(
        JNIEnv * /*env*/, jobject /*thiz*/, jlong session,
        jobject /*inBuf*/, jint /*inLen*/, jobject /*outPcm*/) {
    if (session == 0) return 0;
    // TODO: run dsd-fme demod/framing; route voice frames through mbelib.
    return 0;
}

// Tear down a decode session.
JNIEXPORT void JNICALL
Java_com_sdrdocuwhisper_decode_NativeDecodeEngine_nativeRelease(
        JNIEnv * /*env*/, jobject /*thiz*/, jlong session) {
    if (session == 0) return;
    // TODO: free the decode context.
}

} // extern "C"
