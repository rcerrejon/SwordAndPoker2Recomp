#include <windows.h>
#include <shellapi.h>
#include <commdlg.h>

#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace fs = std::filesystem;
using std::wstring;
using namespace std::string_literals;

struct Handle {
    HANDLE value{};
    explicit Handle(HANDLE h = nullptr) : value(h) {}
    Handle(const Handle&) = delete;
    Handle& operator=(const Handle&) = delete;
    ~Handle() { close(); }
    void close() {
        if (value && value != INVALID_HANDLE_VALUE) CloseHandle(value);
        value = nullptr;
    }
};

fs::path installDir() {
    wchar_t file[32768];
    const auto length = GetModuleFileNameW(nullptr, file, 32768);
    if (!length || length == 32768) throw std::runtime_error("Cannot locate executable");
    return fs::path(file).parent_path();
}

wstring environment(const wchar_t* name) {
    wchar_t value[32768];
    auto length = GetEnvironmentVariableW(name, value, 32768);
    if (length >= 32768) throw std::runtime_error("Environment value too long");
    return wstring(value, length);
}

std::string stamp(bool file = false) {
    SYSTEMTIME t{};
    GetLocalTime(&t);
    char out[64];
    sprintf_s(out, file ? "%04d-%02d-%02d_%02d-%02d-%02d-%03d" : "%04d-%02d-%02d %02d:%02d:%02d.%03d",
              t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute, t.wSecond, t.wMilliseconds);
    return out;
}

struct Log {
    std::ofstream out;
    bool verbose;
    Log(const fs::path& path, bool echo) : verbose(echo) {
        fs::create_directories(path.parent_path());
        out.open(path, std::ios::app);
        if (!out) throw std::runtime_error("Cannot write log file");
    }
    void write(const std::string& line, bool always = false) {
        out << stamp() << " " << line << '\n';
        if (always || verbose || line.find("panicked") != std::string::npos) {
            std::cerr << line << '\n';
            out.flush();
        }
    }
};

wstring quote(const wstring& arg) {
    wstring out = L"\"";
    size_t slashes = 0;
    for (auto c : arg) {
        if (c == L'\\') { ++slashes; continue; }
        out.append(c == L'"' ? 2 * slashes + 1 : slashes, L'\\');
        slashes = 0;
        out += c;
    }
    return out.append(2 * slashes, L'\\') + L'"';
}

int invoke(const fs::path& exe, const std::vector<wstring>& args, const fs::path& cwd,
           Log& log, bool inspect) {
    wstring cmd = quote(exe.native());
    for (const auto& arg : args) cmd += L" " + quote(arg);
    SECURITY_ATTRIBUTES security{sizeof(SECURITY_ATTRIBUTES), nullptr, TRUE};
    Handle read, write;
    if (!CreatePipe(&read.value, &write.value, &security, 0) ||
        !SetHandleInformation(read.value, HANDLE_FLAG_INHERIT, 0))
        throw std::runtime_error("Cannot capture child diagnostics");
    Handle input(CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, &security,
                             OPEN_EXISTING, 0, nullptr));
    STARTUPINFOW si{};
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESTDHANDLES;
    si.hStdOutput = si.hStdError = write.value;
    si.hStdInput = input.value;
    PROCESS_INFORMATION pi{};
    if (!CreateProcessW(exe.c_str(), cmd.data(), nullptr, nullptr, TRUE, CREATE_NO_WINDOW,
                        nullptr, cwd.c_str(), &si, &pi)) {
        auto error = GetLastError();
        throw std::runtime_error("Cannot start " + exe.filename().string() +
                                 " (Windows error " + std::to_string(error) + ")");
    }
    Handle process(pi.hProcess), thread(pi.hThread);
    write.close();
    log.write("Started " + exe.filename().string() + " PID " + std::to_string(pi.dwProcessId));
    std::string pending;
    DWORD size;
    char buffer[8192];
    while (ReadFile(read.value, buffer, sizeof(buffer), &size, nullptr) && size) {
        for (auto c : std::string_view(buffer, size)) {
            if (c == '\n' || pending.size() >= 32768) {
                log.write(pending, inspect);
                pending.clear();
            }
            if (c != '\r' && c != '\n') pending += c;
        }
    }
    if (!pending.empty()) log.write(pending, inspect);
    DWORD code{};
    if (WaitForSingleObject(process.value, INFINITE) != WAIT_OBJECT_0 ||
        !GetExitCodeProcess(process.value, &code)) throw std::runtime_error("Cannot read child exit status");
    log.write(exe.filename().string() + " exit " + std::to_string(code), code != 0);
    return static_cast<int>(code);
}

struct Options {
    fs::path ipa, log;
    bool full = false, mute = false, debug = false, verbose = false, analyze = false;
    bool integer = false, vsync = true, nearest = false;
    int volume = 100;
    wstring orientation = L"portrait";
};

const auto saves = fs::path(L"runtime/touchHLE_sandbox/jp.gaiagames.SwordAndPoker2WW/Documents");

int volumeOf(const wstring& s) {
    if (s.empty() || s.size() > 3 || s.find_first_not_of(L"0123456789") != wstring::npos ||
        std::stoi(s) > 100) throw std::runtime_error("Volume must be 0 to 100");
    return std::stoi(s);
}

void settings(Options& o, const fs::path& file, bool save) {
    if (save) {
        fs::create_directories(file.parent_path());
        const fs::path temp = file.wstring() + L"." + std::to_wstring(GetCurrentProcessId()) + L".tmp";
        std::ofstream out(temp, std::ios::binary);
        const auto path = o.ipa.native();
        out << o.full << ' ' << o.volume << ' ' << o.integer << ' ' << o.nearest << ' ' << o.vsync << '\n';
        out.write(reinterpret_cast<const char*>(path.data()), path.size()*sizeof(wchar_t));
        out.close();
        if (!out || !MoveFileExW(temp.c_str(), file.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH))
            throw std::runtime_error("Cannot save settings");
    } else {
        if (!fs::is_regular_file(file) || fs::file_size(file) > 66000) return;
        std::ifstream in(file, std::ios::binary);
        Options candidate;
        if (!(in >> candidate.full >> candidate.volume >> candidate.integer >> candidate.nearest >> candidate.vsync)
            || in.get() != '\n' || candidate.volume < 0 || candidate.volume > 100) return;
        wstring path;
        wchar_t c;
        while (in.read(reinterpret_cast<char*>(&c), sizeof(c))) {
            if (!c) return;
            path += c;
        }
        if (!in.gcount() && !path.empty()) { candidate.ipa = path; o = candidate; }
    }
}

#include "launcher.hpp"

int execute(Options& o, const fs::path& home, const fs::path& data, const fs::path& reports) {
    if (o.ipa.empty()) throw std::runtime_error("Specify --ipa followed by a file path");
    o.ipa = fs::absolute(o.ipa);
    if (!fs::is_regular_file(o.ipa)) throw std::runtime_error("IPA file not found");
    // Prevent changes or replacement between validation and guest shutdown.
    Handle lock(CreateFileW(o.ipa.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr,
                            OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr));
    if (lock.value == INVALID_HANDLE_VALUE) throw std::runtime_error("Cannot lock IPA for reading");
    if (o.log.empty()) o.log = data/"logs"/(stamp(true)+"-"+std::to_string(GetCurrentProcessId())+".log");
    o.log = fs::absolute(o.log);
    if (o.log.extension() != L".log" && o.log.extension() != L".txt")
        throw std::runtime_error("Choose a .log or .txt log file");
    Log log(o.log, o.verbose || o.debug);
    log.write("Inspection started", true);
    int status = invoke(home/"python/python.exe", {L"-I", (home/"tools/ipa/inspect_ipa.py").native(),
        L"--ipa", o.ipa.native(), L"--reports", reports.native()}, home, log, true);
    if (status || o.analyze) return status;
    const auto runtime = home/"runtime";
    fs::create_directories(data/"runtime");
    Handle instance(CreateFileW((data/"runtime/session.lock").c_str(), GENERIC_WRITE, 0, nullptr,
                               OPEN_ALWAYS, FILE_FLAG_DELETE_ON_CLOSE, nullptr));
    if (instance.value == INVALID_HANDLE_VALUE)
        throw std::runtime_error("Runtime busy or data directory is read-only");
    settings(o, data/"config/settings.bin", true);
    SetEnvironmentVariableW(L"SAP_VOLUME", std::to_wstring(o.mute ? 0 : o.volume).c_str());
    SetEnvironmentVariableW(L"SAP_INTEGER", o.integer ? L"1" : L"0");
    SetEnvironmentVariableW(L"SAP_FILTER", o.nearest ? L"nearest" : L"linear");
    SetEnvironmentVariableW(L"SAP_VSYNC", o.vsync ? L"1" : L"0");
    SetEnvironmentVariableW(L"SAP_DEBUG", o.debug ? L"1" : nullptr);
    SetEnvironmentVariableW(L"RUST_BACKTRACE", o.debug ? L"full" : L"1");
    std::vector<wstring> args{L"--no-error-popup", L"--gles1=gles1_on_gl2"};
    if (o.full) args.emplace_back(L"--fullscreen");
    if (o.orientation != L"portrait") args.push_back(L"--" + o.orientation);
    if (o.debug || o.verbose) args.emplace_back(L"--print-fps");
    args.push_back(o.ipa.native());
    log.write("Launching patched touchHLE v0.3.0", true);
    return invoke(runtime/"touchHLE.exe", args, runtime, log, false);
}

int wmain(int argc, wchar_t** argv) {
    bool gui = argc == 1;
    Options o;
    try {
        auto home = installDir();
        const fs::path managed = environment(L"RECOMPLAUNCHER_DATA");
        if (!managed.empty() && !managed.is_absolute())
            throw std::runtime_error("RECOMPLAUNCHER_DATA must be an absolute path");
        const auto& data = managed.empty() ? home : managed;
        settings(o, data/"config/settings.bin", false);
        if (!managed.empty()) {
            const auto mode = environment(L"RECOMPLAUNCHER_MODE");
            if (mode == L"bigpicture" || mode == L"desktop") o.full = mode == L"bigpicture";
        }
        if (!gui) o.ipa.clear();
        for (int i = 1; i < argc; ++i) {
            const wstring key = argv[i];
            auto value = [&]() -> wstring {
                if (++i == argc) throw std::runtime_error("Missing option value");
                return argv[i];
            };
            if (key == L"--version") { std::cout << "SwordAndPokerRecomp " SAP_VERSION " x64\n"; return 0; }
            else if (key == L"--help") {
                std::cout << "SwordAndPokerRecomp --ipa FILE [--analyze-only] [--verbose] [--debug] "
                    "[--fullscreen|--windowed] [--volume 0..100] [--mute] [--log-file PATH] "
                    "[--integer-scale|--fit] [--filter nearest|linear] [--vsync|--no-vsync] "
                    "[--orientation portrait|landscape-left|landscape-right]\n";
                return 0;
            } else if (key == L"--ipa") o.ipa = value();
            else if (key == L"--log-file") o.log = value();
            else if (key == L"--analyze-only") o.analyze = true;
            else if (key == L"--debug") o.debug = true;
            else if (key == L"--verbose") o.verbose = true;
            else if (key == L"--mute") o.mute = true;
            else if (key == L"--fullscreen" || key == L"--windowed") o.full = key == L"--fullscreen";
            else if (key == L"--integer-scale" || key == L"--fit") o.integer = key == L"--integer-scale";
            else if (key == L"--vsync" || key == L"--no-vsync") o.vsync = key == L"--vsync";
            else if (key == L"--volume") o.volume = volumeOf(value());
            else if (key == L"--orientation") {
                o.orientation = value();
                if (o.orientation != L"portrait" && o.orientation != L"landscape-left" &&
                    o.orientation != L"landscape-right") throw std::runtime_error("Unknown orientation");
            } else if (key == L"--filter") {
                auto filter = value();
                if (filter != L"nearest" && filter != L"linear") throw std::runtime_error("Unknown filter");
                o.nearest = filter == L"nearest";
            } else if (argc == 2 && fs::path(key).extension() == L".ipa") o.ipa = key;
            else throw std::runtime_error("Unknown option. See --help");
        }
        if (gui && !choose(o, data)) return 0;
        int code = execute(o, home, data, (managed.empty() ? fs::current_path() : data)/"reports");
        if (code) {
            auto msg = (code == 3 ? L"Unsupported bundle, CPU or encryption."s :
                        code == 2 ? L"Invalid IPA or inspection error."s : L"Runtime failed."s)
                       + L"\nLog: " + o.log.native();
            std::wcerr << msg << '\n';
            if (gui) MessageBoxW(nullptr, msg.c_str(), L"SwordAndPokerRecomp", MB_ICONERROR);
        }
        return code;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        if (gui) MessageBoxA(nullptr, e.what(), "SwordAndPokerRecomp", MB_ICONERROR);
        return 1;
    }
}
