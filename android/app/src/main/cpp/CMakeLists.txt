cmake_minimum_required(VERSION 3.22.1)
project(sdrdecode LANGUAGES C CXX)

# -----------------------------------------------------------------------------
# Native decode pipeline for Android.
#
# Reuses the open-source decode lineage the Mac build is based on:
#   * mbelib   — AMBE/IMBE software vocoder (C)
#   * dsd-fme  — P25 / DMR / NXDN framing + decode + trunking (C)
#
# Vendor those sources under third_party/ (git submodules or copies) and the
# add_subdirectory() lines below pull them into this build. OP25 is NOT used on
# Android (GNU Radio dependency); dsd-fme covers P25 here instead.
# -----------------------------------------------------------------------------

set(THIRD_PARTY ${CMAKE_CURRENT_SOURCE_DIR}/third_party)

# Uncomment once the sources are vendored:
# add_subdirectory(${THIRD_PARTY}/mbelib  ${CMAKE_BINARY_DIR}/mbelib)
# add_subdirectory(${THIRD_PARTY}/dsd-fme ${CMAKE_BINARY_DIR}/dsd-fme)

# JNI bridge: Kotlin <-> native decode.
add_library(sdrdecode SHARED
    decode_jni.cpp
)

target_include_directories(sdrdecode PRIVATE
    ${THIRD_PARTY}/mbelib/include
    ${THIRD_PARTY}/dsd-fme/include
)

# Link the vendored decoders once available:
# target_link_libraries(sdrdecode PRIVATE mbe dsd-fme)

find_library(log-lib log)
target_link_libraries(sdrdecode PRIVATE ${log-lib})
