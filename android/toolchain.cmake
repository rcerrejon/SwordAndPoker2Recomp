# Pass the same ABI to every nested CMake build, including Dynarmic.
set(ANDROID_ABI "$ENV{SAP_ABI}")
set(ANDROID_PLATFORM android-24)
set(ANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES ON)
set(ANDROID_STL c++_shared)
file(TO_CMAKE_PATH "$ENV{ANDROID_NDK_HOME}" ndk)
include("${ndk}/build/cmake/android.toolchain.cmake")
if(CMAKE_SOURCE_DIR MATCHES "/SDL$")
    # The pinned SDL2 sensor driver uses a zero-timeout poll removed in NDK 27.
    add_compile_options("-include" "${CMAKE_CURRENT_LIST_DIR}/sdl-looper.h")
endif()
