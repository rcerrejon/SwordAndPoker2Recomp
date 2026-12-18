// Read only the requested backend's WASAPI session meter. No desktop recording.
#include <windows.h>
#include <mmdeviceapi.h>
#include <audiopolicy.h>
#include <endpointvolume.h>
#include <wrl/client.h>
#include <algorithm>
#include <iostream>

using Microsoft::WRL::ComPtr;

int measure(DWORD pid) {
    ComPtr<IMMDeviceEnumerator> devices;
    ComPtr<IMMDevice> device;
    ComPtr<IAudioSessionManager2> manager;
    if (FAILED(CoCreateInstance(__uuidof(MMDeviceEnumerator), nullptr, CLSCTX_ALL,
                                IID_PPV_ARGS(&devices))) ||
        FAILED(devices->GetDefaultAudioEndpoint(eRender, eMultimedia, &device)) ||
        FAILED(device->Activate(__uuidof(IAudioSessionManager2), CLSCTX_ALL, nullptr,
                               reinterpret_cast<void**>(manager.GetAddressOf())))) return 2;
    ComPtr<IAudioSessionEnumerator> sessions;
    int count = 0;
    if (FAILED(manager->GetSessionEnumerator(&sessions)) || FAILED(sessions->GetCount(&count))) return 3;
    float maximum = 0;
    int matched = 0;
    for (int i = 0; i < count; ++i) {
        ComPtr<IAudioSessionControl> control;
        ComPtr<IAudioSessionControl2> session;
        ComPtr<IAudioMeterInformation> meter;
        DWORD owner = 0;
        if (FAILED(sessions->GetSession(i, &control)) || FAILED(control.As(&session)) ||
            FAILED(session->GetProcessId(&owner)) || owner != pid || FAILED(control.As(&meter))) continue;
        ++matched;
        for (int k = 0; k < 100; ++k) {
            float peak = 0;
            if (SUCCEEDED(meter->GetPeakValue(&peak))) maximum = std::max(maximum, peak);
            Sleep(20);
        }
    }
    std::cout << "Matching sessions " << matched << ", maximum peak " << maximum << '\n';
    return maximum > 0.0001f ? 0 : 4;
}

int main(int argc, char** argv) {
    if (argc != 2 || FAILED(CoInitializeEx(nullptr, COINIT_MULTITHREADED))) return 1;
    auto pid = std::strtoul(argv[1], nullptr, 10);
    int status = pid ? measure(pid) : 1;
    CoUninitialize();
    return status;
}
