#pragma once

// Small native selection dialog. The game window belongs to SDL in the child.
struct Launcher {
    Options& options;
    const fs::path& home;
    HWND path{}, full{}, volume{};
    bool launch = false;
};

inline LRESULT CALLBACK launcherProc(HWND w, UINT msg, WPARAM wp, LPARAM lp) {
    auto state = reinterpret_cast<Launcher*>(GetWindowLongPtrW(w, GWLP_USERDATA));
    switch (msg) {
    case WM_CREATE: {
        state = static_cast<Launcher*>(reinterpret_cast<CREATESTRUCTW*>(lp)->lpCreateParams);
        SetWindowLongPtrW(w, GWLP_USERDATA, reinterpret_cast<LONG_PTR>(state));
        auto add = [&](const wchar_t* type, const wchar_t* text, int id, int x, int y,
                       int width, DWORD style = 0, int height = 28) {
            HWND item = CreateWindowExW(0, type, text, WS_VISIBLE | WS_CHILD | WS_TABSTOP | style,
                x, y, width, height, w, reinterpret_cast<HMENU>(static_cast<INT_PTR>(id)),
                GetModuleHandleW(nullptr), nullptr);
            SendMessageW(item, WM_SETFONT, reinterpret_cast<WPARAM>(GetStockObject(DEFAULT_GUI_FONT)), TRUE);
            return item;
        };
        add(L"STATIC", L"Sword & Poker 2    /    iPhone OS 3.0    /    ARMv6", 0, 18, 17, 450, SS_NOPREFIX);
        add(L"STATIC", L"Select or drop your original IPA. Encrypted applications cannot run.", 0, 18, 43, 482);
        state->path = add(L"EDIT", state->options.ipa.c_str(), 101, 18, 73, 373, WS_BORDER | ES_AUTOHSCROLL);
        add(L"BUTTON", L"Select IPA...", 102, 400, 72, 98);
        state->full = add(L"BUTTON", L"Fullscreen", 103, 18, 116, 132, BS_AUTOCHECKBOX);
        SendMessageW(state->full, BM_SETCHECK, state->options.full ? BST_CHECKED : BST_UNCHECKED, 0);
        add(L"STATIC", L"Volume (0–100)", 0, 176, 122, 102);
        state->volume = add(L"EDIT", std::to_wstring(state->options.volume).c_str(),
                            104, 283, 117, 55, WS_BORDER | ES_NUMBER);
        add(L"STATIC", L"Patched touchHLE 0.3.0   •   Alt+Enter toggles fullscreen   •   Esc exits", 0, 18, 164, 490);
        add(L"BUTTON", L"Open saves", 105, 18, 203, 108);
        add(L"BUTTON", L"Open logs", 106, 136, 203, 108);
        add(L"BUTTON", L"Launch", 107, 365, 202, 133, BS_DEFPUSHBUTTON);
        DragAcceptFiles(w, TRUE);
        return 0;
    }
    case WM_DROPFILES: {
        auto drop = reinterpret_cast<HDROP>(wp);
        wchar_t file[32768]{};
        if (DragQueryFileW(drop, 0, file, 32768)) SetWindowTextW(state->path, file);
        DragFinish(drop);
        return 0;
    }
    case WM_COMMAND: {
        if (!state || HIWORD(wp) != BN_CLICKED) break;
        wchar_t file[32768]{};
        switch (LOWORD(wp)) {
        case 102: {
            OPENFILENAMEW dialog{};
            dialog.lStructSize = sizeof(dialog);
            dialog.hwndOwner = w;
            dialog.lpstrFilter = L"iOS application (*.ipa)\0*.ipa\0";
            dialog.lpstrFile = file;
            dialog.nMaxFile = 32768;
            dialog.Flags = OFN_FILEMUSTEXIST | OFN_NOCHANGEDIR;
            if (GetOpenFileNameW(&dialog)) SetWindowTextW(state->path, file);
            return 0;
        }
        case 105:
        case 106: {
            auto dir = state->home / (LOWORD(wp) == 105 ? saves : fs::path("logs"));
            std::error_code ec;
            fs::create_directories(dir, ec);
            if (ec || reinterpret_cast<INT_PTR>(ShellExecuteW(w, L"open", dir.c_str(), nullptr, nullptr, SW_SHOW)) <= 32)
                MessageBoxW(w, L"Cannot open this folder.", L"Folder error", MB_ICONERROR);
            return 0;
        }
        case IDOK:
        case 107: {
            try {
                GetWindowTextW(state->volume, file, 32768);
                state->options.volume = volumeOf(file);
                state->options.full = SendMessageW(state->full, BM_GETCHECK, 0, 0) == BST_CHECKED;
                GetWindowTextW(state->path, file, 32768);
                if (!fs::is_regular_file(file)) throw std::runtime_error("Choose an existing IPA.");
                state->options.ipa = file;
                state->launch = true;
                DestroyWindow(w);
            } catch (const std::exception& e) {
                MessageBoxA(w, e.what(), "Check settings", MB_ICONWARNING);
            }
            return 0;
        }
        case IDCANCEL: DestroyWindow(w); return 0;
        }
        break;
    }
    case WM_DESTROY: PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(w, msg, wp, lp);
}

inline bool choose(Options& options, const fs::path& home) {
    Launcher state{options, home};
    WNDCLASSW cls{};
    cls.hInstance = GetModuleHandleW(nullptr);
    cls.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    cls.lpszClassName = L"SwordAndPokerRecomp";
    cls.lpfnWndProc = launcherProc;
    cls.hbrBackground = GetSysColorBrush(COLOR_BTNFACE);
    if (!RegisterClassW(&cls)) throw std::runtime_error("Window registration failed");
    auto style = WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX;
    RECT rect{0, 0, 516, 250};
    AdjustWindowRect(&rect, style, FALSE);
    HWND w = CreateWindowW(cls.lpszClassName, cls.lpszClassName, style,
                           CW_USEDEFAULT, CW_USEDEFAULT, rect.right-rect.left, rect.bottom-rect.top,
                           nullptr, nullptr, cls.hInstance, &state);
    if (!w) throw std::runtime_error("Window creation failed");
    ShowWindow(w, SW_SHOW);
    MSG msg{};
    while (GetMessageW(&msg, nullptr, 0, 0) > 0) {
        if (!IsDialogMessageW(w, &msg)) {
            TranslateMessage(&msg);
            DispatchMessageW(&msg);
        }
    }
    return state.launch;
}
