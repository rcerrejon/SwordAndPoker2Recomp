"""Read-only iOS bundle inspection. No extraction and no external packages."""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import plistlib
import re
import struct
import sys
import zipfile

BUNDLE = "jp.gaiagames.SwordAndPoker2WW"
TESTED = "41eafd5161c26ba610500087ca63feceffa23ea5bba5c7085ca2e2494cf0df7a"
CPU = {7: "x86", 0x1000007: "x86_64", 12: "ARM", 0x100000C: "arm64"}
ARM = {0: "arm", 5: "armv4t", 6: "armv6", 7: "armv5tej", 8: "arm_xscale",
       9: "armv7", 10: "armv7f", 11: "armv7s", 12: "armv7k", 14: "armv6m",
       15: "armv7m", 16: "armv7em"}
MAGIC = {bytes.fromhex(k): v for k, v in [
    ("cefaedfe", ("<", 32)), ("cffaedfe", ("<", 64)),
    ("feedface", (">", 32)), ("feedfacf", (">", 64))]}
FAT = {bytes.fromhex(k): v for k, v in [
    ("cafebabe", (">", 20)), ("bebafeca", ("<", 20)),
    ("cafebabf", (">", 32)), ("bfbafeca", ("<", 32))]}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def thin(b):
    require(b[:4] in MAGIC, "Unknown Mach-O signature")
    endian, bits = MAGIC[b[:4]]
    header = 32 if bits == 64 else 28
    cpu, sub, kind, count, size = struct.unpack_from(endian + "5I", b, 4)
    require(kind == 2 and 0 < count <= 16384 and header + size <= len(b),
            "Invalid Mach-O executable or load command range")
    cursor, end = header, header + size
    libs, ids, imports = [], [], set()
    symbols = dict(total=0, stabs=0, defined=0, undefined=0, dwarf=False)
    for _ in range(count):
        cmd, n = struct.unpack_from(endian + "II", b, cursor)
        require(n >= 8 and n % 4 == 0 and cursor + n <= end, "Invalid command size")
        part = b[cursor:cursor+n]
        cursor += n
        if cmd in (12, 0x80000018, 0x8000001F, 0x80000023, 0x20):
            offset, = struct.unpack_from(endian + "I", part, 8)
            require(24 <= offset < n and b"\0" in part[offset:], "Invalid dylib name")
            libs.append(part[offset:].split(b"\0", 1)[0].decode("utf8"))
        elif cmd in (33, 44):
            start, length, cryptid = struct.unpack_from(endian + "III", part, 8)
            require(start + length <= len(b), "Invalid encryption range")
            ids.append(cryptid)
        elif cmd in (1, 25):
            require(n >= (56 if cmd == 1 else 72), "Invalid segment")
            symbols["dwarf"] |= part[8:24].rstrip(b"\0") == b"__DWARF"
        elif cmd == 2:
            offset, total, strings, length = struct.unpack_from(endian + "4I", part, 8)
            step = 12 if bits == 32 else 16
            require(total <= 1000000 and offset + total*step <= len(b)
                    and strings + length <= len(b), "Invalid symbol table")
            symbols["total"] = total
            for pos in range(offset, offset + total*step, step):
                index, flags = struct.unpack_from(endian + "IB", b, pos)
                if flags & 0xE0:
                    symbols["stabs"] += 1
                elif flags & 14:
                    symbols["defined"] += 1
                else:
                    symbols["undefined"] += 1
                    require(index < length, "Bad string index")
                    name = b[strings+index:min(strings+length, strings+index+512)]
                    imports.add(name.split(b"\0", 1)[0].decode("utf8", "replace"))
    require(cursor == end, "Load command count mismatch")
    arch = CPU.get(cpu, f"CPU-{cpu}")
    variant = ARM.get(sub & 0xFFFFFF, f"arm-{sub}") if cpu == 12 else arch
    frameworks = sorted({x.split(".framework/")[0].split("/")[-1] for x in libs
                         if ".framework/" in x})
    graphics = ("OpenGLES", "QuartzCore", "CoreGraphics", "Metal", "GLKit")
    audio = ("OpenAL", "AudioToolbox", "MediaPlayer", "AVFoundation", "CoreAudio")
    return dict(cpu=cpu, subtype=sub, architecture=arch, variant=variant, bits=bits,
                endian=endian, frameworks=frameworks, libraries=libs,
                graphics=sorted(set(graphics) & set(frameworks)),
                audio=sorted(set(audio) & set(frameworks)), symbols=symbols,
                imports=sorted(imports), cryptids=ids, encrypted=any(ids),
                sha256=hashlib.sha256(b).hexdigest())


def macho(b):
    if b[:4] not in FAT:
        return [thin(b)]
    endian, stride = FAT[b[:4]]
    count, = struct.unpack_from(endian + "I", b, 4)
    require(0 < count <= 64, "Invalid fat slice count")
    slices, ranges = [], []
    for i in range(count):
        fmt = "IIQQII" if stride == 32 else "5I"
        cpu, sub, start, size, *_ = struct.unpack_from(endian+fmt, b, 8+i*stride)
        require(start >= 8 + count*stride and start+size <= len(b)
                and all(start >= y or start+size <= x for x, y in ranges), "Bad fat range")
        ranges.append((start, start+size))
        item = thin(b[start:start+size])
        require((cpu, sub) == (item["cpu"], item["subtype"]), "Fat header mismatch")
        slices.append(item)
    return slices


def inspect(path):
    require(path.suffix.lower() == ".ipa", "Expected an .ipa file")
    require(path.stat().st_size <= 2**31, "IPA larger than 2 GiB")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        require(len(entries) <= 100000 and sum(e.file_size for e in entries) <= 2**32,
                "Archive exceeds inventory limits")
        seen = set()
        for e in entries:
            name = e.filename
            require(name and name.casefold() not in seen and not e.flag_bits & 1
                    and e.orig_filename == name and not name.startswith("/")
                    and "\\" not in name and ":" not in name
                    and not set(name.rstrip("/").split("/")) & {"", ".", ".."},
                    "Unsafe, duplicate or encrypted ZIP entry")
            if e.external_attr >> 28 == 10:
                # Legacy bundles can contain this relative signature link. Never follow it.
                require(name.endswith(".app/CodeResources") and e.file_size == 28
                        and z.read(e) == b"_CodeSignature/CodeResources", "Unexpected ZIP symlink")
            seen.add(name.casefold())
        roots = [n for n in z.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n)]
        require(len(roots) == 1, "Expected exactly one top-level application")
        plist = roots[0]
        base = plist[:-10]
        for name in z.namelist():
            if re.match(r"Payload/[^/]+\.app/", name):
                require(name.startswith(base), "Ambiguous application root")
        require(z.getinfo(plist).file_size <= 4194304, "Oversized plist")
        info = plistlib.loads(z.read(plist))
        require(isinstance(info, dict), "Invalid Info.plist")
        exe = info.get("CFBundleExecutable")
        bundle = info.get("CFBundleIdentifier")
        require(isinstance(exe, str) and exe and not re.search(r"[/\\:\x00]", exe)
                and isinstance(bundle, str) and re.fullmatch(r"[\w.-]+", bundle),
                "Missing or invalid executable / identifier")
        require(z.getinfo(base+exe).file_size <= 268435456, "Executable too large")
        binary = z.read(base+exe)
        slices = macho(binary)
        resources = [e for e in entries if e.filename.startswith(base) and not e.is_dir()
                     and e.filename not in (base+exe, plist)]
        inventory = collections.Counter()
        locales = set()
        for e in resources:
            p = PurePosixPath(e.filename)
            inventory[p.suffix.lower() or "(none)"] += 1
            locales.update(s[:-6] for s in p.parts if s.endswith(".lproj"))
        # Fully consume each member to check CRCs without writing any files.
        members = []
        resource_names = {e.filename for e in resources}
        for e in entries:
            if e.is_dir():
                continue
            with z.open(e) as member:
                checksum = hashlib.file_digest(member, "sha256").hexdigest()
            if e.filename in resource_names:
                members.append(dict(path=e.filename[len(base):], bytes=e.file_size, sha256=checksum))
        reasons = []
        if bundle != BUNDLE:
            reasons.append("Unexpected application identifier")
        if any(s["encrypted"] for s in slices):
            reasons.append("Encrypted Mach-O. Execution refused")
        if not any(s["variant"] in {"armv6", "armv7", "armv7s"} and s["bits"] == 32
                   and s["endian"] == "<" for s in slices):
            reasons.append("No supported 32-bit ARM slice")
        nested = [n for n in z.namelist() if n.endswith(".app/Info.plist") and n != plist]
        return dict(root=base, ignored_nested_plists=nested,
                    name=info.get("CFBundleDisplayName") or info.get("CFBundleName"),
                    bundle_id=bundle, version=info.get("CFBundleShortVersionString",
                                                       info.get("CFBundleVersion")),
                    build=info.get("CFBundleVersion"), minimum_ios=info.get("MinimumOSVersion"),
                    executable=exe, ipa_sha256=digest, executable_sha256=hashlib.sha256(binary).hexdigest(),
                    plist_sha256=hashlib.sha256(z.read(plist)).hexdigest(),
                    orientations={k: v for k, v in info.items() if k.startswith(
                        ("UISupportedInterfaceOrientations", "UIInterfaceOrientation"))},
                    localization=dict(region=info.get("CFBundleDevelopmentRegion"),
                                      declared=info.get("CFBundleLocalizations", []),
                                      lproj=sorted(locales)),
                    resources=dict(files=len(resources), bytes=sum(e.file_size for e in resources),
                                   extensions=dict(sorted(inventory.items()))),
                    inventory=members, slices=slices, blockers=reasons)


def report(data, folder):
    folder.mkdir(parents=True, exist_ok=True)
    lines = ["# IPA analysis", ""]
    matrix = ["# Static compatibility", "", "Runtime behavior requires separate testing.", "",
              "| CPU | Dependency | Evidence |", "|---|---|---|"]
    for k, v in data.items():
        if k not in {"slices", "inventory"}:
            lines.append(f"- {k} — {v}")
    lines += ["", "See ipa-analysis.json for per-resource sizes, hashes and imported symbols."]
    for s in data["slices"]:
        lines += ["", "## "+s["variant"], ""]
        lines.extend(f"- {k} — {v}" for k, v in s.items() if k != "imports")
        for lib in s["libraries"]:
            area = next((k for k in ("graphics", "audio") if any(
                f"/{f}.framework/" in lib for f in s[k])), "platform")
            matrix.append(f"| {s['variant']} | {lib} | {area} import |")
        matrix.append(f"| {s['variant']} | Encryption | cryptid {s['cryptids'] or 'absent'} |")
    matrix += ["", "Launch blockers — " + (", ".join(data["blockers"]) or "none detected statically")]
    if data["ipa_sha256"] == TESTED:
        matrix += ["", "## Prior Windows observations for this exact archive", "",
                   "These results were recorded on 2026-12-18 with the project patch. "
                   "Inspection alone does not run the application.", "",
                   "| Area | Observed | Scope |", "|---|---|---|",
                   "| ARMv6 / UIKit | Boot, menu and slot selection | Original executable |",
                   "| OpenGLES | 320 × 480 portrait | GLES1-on-GL2, RTX 4090 |",
                   "| Input | Click and drag | Mystic Forest B01F cleared, including Mushroom Fencer |",
                   "| AudioToolbox | MP3 music and IMA4 queue activity | OpenAL output and mute measured |",
                   "| Storage | Slot A restored | B01F at 19/24 and 12 gems, B02F at 24/24 and 141 gems |",
                   "| MediaPlayer | Not isolated | No broad framework claim |"]
    for name, body in [("ipa-analysis.json", json.dumps(data, indent=2)),
                       ("ipa-analysis.md", "\n".join(lines)),
                       ("compatibility-matrix.md", "\n".join(matrix))]:
        dest = folder/name
        tmp = folder/(name+f".{os.getpid()}.tmp")
        with tmp.open("x", encoding="utf8") as f:
            f.write(body+"\n")
        tmp.replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ipa", type=Path, required=True)
    parser.add_argument("--reports", type=Path, default=Path("reports"))
    args = parser.parse_args()
    try:
        data = inspect(args.ipa)
        report(data, args.reports)
        print(data["bundle_id"], data["version"], data["ipa_sha256"])
        print("Architectures:", ", ".join(s["variant"] for s in data["slices"]))
        if data["blockers"]:
            print("; ".join(data["blockers"]), file=sys.stderr)
            sys.exit(3)
    except Exception as exc:
        print(f"Inspection failed: {exc}", file=sys.stderr)
        sys.exit(2)
