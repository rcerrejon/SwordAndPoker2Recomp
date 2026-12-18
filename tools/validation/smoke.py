"""Opt-in real guest smoke test. Uses an isolated install and a private OpenAL wave sink."""
import argparse
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import time

user = c.WinDLL("user32", use_last_error=True)
user.PostMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
user.GetWindowThreadProcessId.argtypes = [w.HWND, c.POINTER(w.DWORD)]
user.GetClassNameW.argtypes = [w.HWND, w.LPWSTR, c.c_int]
user.GetDlgItem.argtypes = [w.HWND, c.c_int]
user.GetDlgItem.restype = w.HWND
user.SendMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
user.SetWindowPos.argtypes = [w.HWND, w.HWND, c.c_int, c.c_int, c.c_int, c.c_int, w.UINT]


def find_window(pid, prefix):
    matches = []

    @c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def visit(hwnd, _):
        owner = w.DWORD()
        user.GetWindowThreadProcessId(hwnd, c.byref(owner))
        if owner.value == pid:
            name = c.create_unicode_buffer(256)
            user.GetClassNameW(hwnd, name, 256)
            if name.value == prefix:
                matches.append(hwnd)
        return True

    user.EnumWindows(visit, 0)
    return matches[0] if matches else None


def wait_for(check, seconds=12):
    until = time.monotonic()+seconds
    while time.monotonic() < until:
        result = check()
        if result:
            return result
        time.sleep(0.08)
    raise RuntimeError(f"Timeout waiting for {check}")


def hidden():
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0
    return si


def unpack_release(archive, dest):
    sidecar = archive.with_suffix(".zip.sha256")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != sidecar.read_text(encoding="ascii").split()[0]:
        raise RuntimeError("Archive SHA-256 mismatch")
    shutil.unpack_archive(archive, dest)
    print("Verified ZIP", digest, flush=True)


def stop_stuck_guest(pid, runtime):
    # Pin the handle and verify the image before terminating a timed-out child.
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    kernel.OpenProcess.restype = w.HANDLE
    kernel.QueryFullProcessImageNameW.argtypes = [w.HANDLE, w.DWORD, w.LPWSTR, c.POINTER(w.DWORD)]
    kernel.TerminateProcess.argtypes = [w.HANDLE, w.UINT]
    kernel.CloseHandle.argtypes = [w.HANDLE]
    handle = kernel.OpenProcess(0x1000 | 1, False, pid)
    if handle:
        try:
            path = c.create_unicode_buffer(32768)
            length = w.DWORD(len(path))
            if (kernel.QueryFullProcessImageNameW(handle, 0, path, c.byref(length))
                    and Path(path.value) == runtime/"touchHLE.exe"):
                kernel.TerminateProcess(handle, 1)
        finally:
            kernel.CloseHandle(handle)


def launcher(exe, expected_volume, env=None, fullscreen=None):
    with subprocess.Popen([exe], cwd=exe.parent, env=env, startupinfo=hidden()) as process:
        try:
            hwnd = wait_for(lambda: find_window(process.pid, "SwordAndPokerRecomp"))
            field = user.GetDlgItem(hwnd, 104)
            value = c.create_unicode_buffer(16)
            user.SendMessageW(field, 13, len(value), c.addressof(value))
            assert value.value == str(expected_volume), value.value
            if fullscreen is not None:
                checkbox = user.GetDlgItem(hwnd, 103)
                assert checkbox and user.SendMessageW(checkbox, 0x00F0, 0, 0) == int(fullscreen)
            user.PostMessageW(hwnd, 16, 0, 0)
            assert process.wait(5) == 0
        finally:
            if process.poll() is None:
                process.kill()


def tap(hwnd, x, y):
    pos = x + (y << 16)
    for button, state in ((513, 1), (514, 0)):
        if not user.PostMessageW(hwnd, 512, 1-state, pos) or not user.PostMessageW(hwnd, button, state, pos):
            raise c.WinError(c.get_last_error())
        time.sleep(0.14)


def smoke(root, ipa, flags, attempt, profile=None):
    import re
    log = root/f"attempt{attempt}.log"
    runtime = root/"runtime"
    wave = runtime/"test.wav"
    wave.unlink(missing_ok=True)
    conf = root/"alsoft.ini"
    conf.write_text("[general]\ndrivers=wave\nsample-type=int16\ndither=false\n"
                    "[wave]\nfile=test.wav\n", encoding="ascii")
    env = dict(os.environ, SAP_QA="1", ALSOFT_CONF=str(conf), ALSOFT_DRIVERS="wave")
    cmd = [root/"SwordAndPokerRecomp.exe", "--ipa", ipa, "--debug", "--windowed",
           "--log-file", log, *flags]
    if profile:
        data = root/"recompdata"
        data.mkdir()
        env.update(RECOMPLAUNCHER="1", RECOMPLAUNCHER_DATA=str(data), RECOMPLAUNCHER_MODE="desktop")
        start = profile["start"]
        cmd = [root/start["program"][0], *(a.replace("{input:game}", str(ipa)) for a in start["args"]), *flags]
        log_dir = Path(profile["folders"]["logs"][0]["path"].replace("{data}", str(data)))

    def read():
        if profile:
            path = next(log_dir.glob("*.log"), None)
            return path.read_text(encoding="utf8", errors="replace") if path else ""
        return log.read_text(encoding="utf8", errors="replace") if log.exists() else ""

    with subprocess.Popen(cmd, cwd=root, env=env, startupinfo=hidden(),
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as process:
        hwnd = None
        try:
            pid = int(wait_for(lambda: re.search(r"Started touchHLE.exe PID (\d+)", read())).group(1))
            hwnd = wait_for(lambda: find_window(pid, "SDL_app"))
            wait_for(lambda: "Submitting decoded MP3" in read(), 20)
            time.sleep(5)
            hwnd = wait_for(lambda: find_window(pid, "SDL_app"))
            request = runtime/"capture.request"
            for attempt_frame in range(1, 21):
                request.touch()
                wait_for(lambda: read().count("QA capture 320x480") >= attempt_frame)
                pixels = (runtime/"capture.rgba").read_bytes()
                if len(pixels) == 320*480*4 and len(set(pixels[::4])) > 80:
                    break
                time.sleep(0.3)
            else:
                raise RuntimeError(f"No nonblank guest frame, last byte count {len(pixels)}")
            tap(hwnd, 160, 314)
            wait_for(lambda: "Mouse up (160, 314)" in read(), 3)
            # Earlier clicks can advance a title animation instead of opening
            # the menu. Confirm the guest itself loads its save-slot screen.
            slot_marker = "--- 2d_saveslot.png ---"
            for _ in range(4):
                time.sleep(1.3)
                if slot_marker in read():
                    break
                tap(hwnd, 161, 295)
            wait_for(lambda: slot_marker in read(), 4)
            assert "Mouse up (161, 295)" in read()
            wait_for(lambda: "Decoding original IMA4" in read(), 3)
            user.SetWindowPos(hwnd, 0, 0, 0, 780, 630, 22)
            time.sleep(0.5)
            tap(hwnd, 5, 335)
            time.sleep(0.2)
            assert "Mouse down (5, 335)" not in read()
            for enabled in ("true", "false"):
                for m, k, bits in [(256,18,0x380001), (256,13,0x1C0001),
                                   (257,13,0xC01C0001), (257,18,0xC0380001)]:
                    user.PostMessageW(hwnd, m, k, bits)
                wait_for(lambda: "Fullscreen: "+enabled in read())
                time.sleep(0.4)
            user.PostMessageW(hwnd, 256, 27, 0x10001)
            user.PostMessageW(hwnd, 257, 27, 0xC0010001)
            assert process.wait(8) == 0
            assert "User requested quit" in read() and "panicked" not in read()
        except BaseException:
            print(read()[-2400:])
            raise
        finally:
            if process.poll() is None:
                if hwnd:
                    user.PostMessageW(hwnd, 16, 0, 0)
                try:
                    process.wait(4)
                except subprocess.TimeoutExpired:
                    if 'pid' in locals():
                        stop_stuck_guest(pid, runtime)
                    process.kill()
    if profile:
        assert Path(profile["saves"][0].replace("{data}", str(data))).is_dir()
        assert (data/"runtime/touchHLE_log.txt").is_file()
        assert not (data/"runtime/session.lock").exists()
        assert (data/"reports/ipa-analysis.json").is_file()
        assert (data/"config/settings.bin").read_bytes().startswith(b"0 37 0 0 1\n")
        assert not (runtime/"touchHLE_sandbox").exists()
        assert not any((root/name).exists() for name in ("config", "logs", "reports"))
    audio = wave.read_bytes()
    assert audio.startswith(b"RIFF") and struct.unpack_from("<H", audio, 34)[0] == 16
    samples = memoryview(audio)[audio.index(b"data")+8:].cast("h")
    peak = max(abs(min(samples)), max(samples))
    assert len(samples) > 100000
    if "--mute" in flags:
        assert peak == 0, peak
    else:
        assert peak > 100, peak
    return dict(attempt=attempt, flags=flags, samples=len(samples), peak=peak,
                save_slot_resource_loaded=slot_marker in read(),
                exit=process.returncode, fps=re.findall(r"FPS: ([\d.]+)", read())[:5])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Smoke assertions require Python without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ipa", type=Path, required=True)
    package = parser.add_mutually_exclusive_group()
    package.add_argument("--dist", type=Path, help="override with a local install tree")
    package.add_argument("--archive", type=Path,
                         default=Path("dist/SwordAndPokerRecomp-windows-x64.zip"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)/"portable test"
        if args.dist:
            shutil.copytree(args.dist, dest, ignore=shutil.ignore_patterns(
                "config", "touchHLE_sandbox", "recompdata", "logs", "reports", "*.ipa", "*.log"))
        else:
            unpack_release(args.archive, dest)
        profile = json.loads((dest/"recomplauncher.json").read_text(encoding="utf8"))
        options = {s["id"]: s for s in profile["settings"]}
        flags = [a.replace("{value}", "37") for a in options["volume"]["args"]]
        flags += next(c["args"] for c in options["diagnostics"]["choices"] if c["label"] == "Debug")
        results = [smoke(dest, args.ipa.resolve(), flags, "RecompLauncher", profile)]
        print(results[0], flush=True)
        launcher(dest/"SwordAndPokerRecomp.exe", 100)
        for i, flags in enumerate((["--volume", "65"], ["--mute"], ["--filter", "nearest",
                                    "--integer-scale", "--no-vsync"])):
            results.append(smoke(dest, args.ipa.resolve(), flags, i+1))
            print(results[-1], flush=True)
            launcher(dest/"SwordAndPokerRecomp.exe", 65)
        Path("reports").mkdir(exist_ok=True)
        Path("reports/smoke.json").write_text(json.dumps(results, indent=2))
