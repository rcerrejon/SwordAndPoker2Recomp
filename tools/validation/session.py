"""Local Windows regression controls for one isolated guest, in viewport pixels."""
import argparse
import ctypes as c
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke import find_window, hidden, tap, unpack_release, user, wait_for

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/".local/session"
RUNTIME = WORK/"runtime"
LOG = WORK/"run.log"


def read_log():
    return LOG.read_text(encoding="utf8", errors="replace") if LOG.exists() else ""


def start(ipa, seed):
    if not WORK.exists():
        archive = ROOT/"dist/SwordAndPokerRecomp-windows-x64.zip"
        unpack_release(archive, WORK)
        if seed:
            shutil.copytree(seed, RUNTIME/"touchHLE_sandbox")
    elif seed:
        raise ValueError("Refusing to overwrite an existing QA session")
    if (RUNTIME/"session.lock").exists():
        raise RuntimeError("QA session is already running")
    if LOG.exists():
        LOG.rename(WORK/f"previous-{time.time_ns()}.log")
    process = subprocess.Popen([WORK/"SwordAndPokerRecomp.exe", "--ipa", ipa.resolve(),
                                "--windowed", "--debug", "--log-file", LOG],
                               cwd=WORK, env=dict(os.environ, SAP_QA="1"),
                               startupinfo=hidden(), stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
    print("QA host PID", process.pid, flush=True)
    wait_for(lambda: "Submitting decoded MP3" in read_log(), 20)
    time.sleep(5)


def drag(hwnd, x, y, tx, ty):
    def send(message, held, x, y):
        if not user.PostMessageW(hwnd, message, held, x+(y << 16)):
            raise c.WinError(c.get_last_error())
    send(512, 0, x, y)
    send(513, 1, x, y)
    time.sleep(0.14)
    for i in range(1, 13):
        send(512, 1, round(x+(tx-x)*i/12), round(y+(ty-y)*i/12))
        time.sleep(0.03)
    send(512, 1, tx, ty)
    send(514, 0, tx, ty)


def frame():
    def captures():
        return re.findall(r"QA capture (\d+)x(\d+)", read_log())
    before = len(captures())
    (RUNTIME/"capture.request").touch()
    wait_for(lambda: len(captures()) > before, 4)
    width, height = map(int, captures()[-1])
    pixels = (RUNTIME/"capture.rgba").read_bytes()
    stride = 4*width
    if len(pixels) != stride*height:
        raise ValueError("Incomplete guest frame")
    def chunk(tag, data):
        return struct.pack(">I", len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))
    rows = b"".join(b"\0"+pixels[i:i+stride] for i in reversed(range(0, len(pixels), stride)))
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    (WORK/"frame.png").write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                                   + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=Path, help="authorized IPA to launch")
    parser.add_argument("--seed", type=Path, help="test sandbox to copy on first launch only")
    parser.add_argument("--quit", action="store_true")
    parser.add_argument("--wait", type=float, default=0.5)
    parser.add_argument("actions", nargs="*", help="x,y or x,y,toX,toY or wait seconds")
    args = parser.parse_args()
    if args.start:
        start(args.start, args.seed)
    match = re.search(r"Started touchHLE.exe PID (\d+)", read_log())
    if not match or "touchHLE.exe exit" in read_log() or not (RUNTIME/"session.lock").exists():
        raise RuntimeError("No active test session")
    pid = int(match.group(1))
    hwnd = find_window(pid, "SDL_app")
    if not hwnd:
        raise RuntimeError("SDL test window missing")
    if args.quit:
        user.PostMessageW(hwnd, 256, 27, 0x10001)
        user.PostMessageW(hwnd, 257, 27, 0xC0010001)
        wait_for(lambda: "touchHLE.exe exit 0" in read_log())
        print("Guest exited cleanly")
        return
    for action in args.actions:
        if "," not in action:
            time.sleep(float(action))
            continue
        coords = list(map(int, action.split(",")))
        if len(coords) == 2:
            tap(hwnd, *coords)
        else:
            drag(hwnd, *coords)
        time.sleep(0.25)
    time.sleep(args.wait)
    frame()


if __name__ == "__main__":
    main()
