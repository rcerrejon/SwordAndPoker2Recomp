"""Synthetic fixtures only. No user archive is needed or executed."""
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv.pop(1)) if len(sys.argv) > 1 else ROOT/"dist/windows-x64"
spec = importlib.util.spec_from_file_location("inspect_ipa", ROOT/"tools/ipa/inspect_ipa.py")
ipa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ipa)
ui_spec = importlib.util.spec_from_file_location("smoke", ROOT/"tools/validation/smoke.py")
ui = importlib.util.module_from_spec(ui_spec)
ui_spec.loader.exec_module(ui)


def thin(cpu=12, variant=6, encrypted=0):
    lib = b"/System/Library/Frameworks/OpenGLES.framework/OpenGLES\0"
    lib = lib.ljust((len(lib)+3)//4*4, b"\0")
    cmds = struct.pack("<5I", 33, 20, 0, 0, encrypted)
    cmds += struct.pack("<6I", 12, 24+len(lib), 24, 0, 0, 0) + lib
    return struct.pack("<7I", 0xfeedface, cpu, variant, 2, 2, len(cmds), 0)+cmds


def fixture(path, binary=None, extra="", bundle=ipa.BUNDLE, fmt=plistlib.FMT_BINARY):
    info = dict(CFBundleExecutable="Example", CFBundleDisplayName="Fiction",
                CFBundleVersion="1", CFBundleIdentifier=bundle, MinimumOSVersion="3.0")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Payload/Test.app/Info.plist", plistlib.dumps(info, fmt=fmt))
        z.writestr("Payload/Test.app/Example", thin() if binary is None else binary)
        z.writestr("Payload/Test.app/en.lproj/dummy.caf", b"fixture")
        if extra:
            z.writestr(extra, b"example")


class Archive(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root/"input á.ipa"

    def test_metadata(self):
        for fmt in (plistlib.FMT_BINARY, plistlib.FMT_XML):
            fixture(self.path, fmt=fmt)
            before = self.path.read_bytes()
            data = ipa.inspect(self.path)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(data["name"], "Fiction")
            self.assertEqual(data["localization"]["lproj"], ["en"])
            self.assertEqual(data["slices"][0]["graphics"], ["OpenGLES"])
            self.assertEqual(data["resources"]["files"], 1)
            self.assertEqual(data["inventory"][0]["bytes"], 7)
            self.assertEqual(len(data["inventory"][0]["sha256"]), 64)
            self.assertFalse(data["blockers"])

    def test_fat(self):
        a, b = thin(), thin(variant=9, encrypted=1)
        fat = struct.pack(">12I", 0xcafebabe, 2, 12, 6, 48, len(a), 0,
                          12, 9, 48+len(a), len(b), 0)+a+b
        fixture(self.path, fat)
        data = ipa.inspect(self.path)
        self.assertEqual([s["variant"] for s in data["slices"]], ["armv6", "armv7"])
        self.assertTrue(data["blockers"])
        with self.assertRaises(ValueError):
            ipa.macho(fat[:-1])

    def test_invalid(self):
        for binary, extra in [(b"bad", ""), (thin()[:-1], ""), (thin(), "../evil"),
                              (thin(), "Payload/Other.app/Info.plist")]:
            fixture(self.path, binary, extra)
            with self.assertRaises(ValueError):
                ipa.inspect(self.path)
        fixture(self.path, thin(cpu=7))
        self.assertTrue(ipa.inspect(self.path)["blockers"])
        self.assertFalse((self.root.parent/"evil").exists())

    def host(self, *args):
        return subprocess.run([OUT/"SwordAndPokerRecomp.exe", *args], cwd=self.root,
                              capture_output=True, timeout=20)

    def test_host_invalid(self):
        self.assertNotEqual(self.host("--ipa", self.path).returncode, 0)
        self.assertNotEqual(self.host("--unknown").returncode, 0)
        self.assertNotEqual(self.host("--volume", "110").returncode, 0)

    def test_recomplauncher(self):
        profile = json.loads((OUT/"recomplauncher.json").read_text(encoding="utf8"))
        self.assertEqual(profile, json.loads((ROOT/"recomplauncher.json").read_text(encoding="utf8")))
        self.assertEqual(profile["inputs"][0]["formats"], [{"type": "file", "extensions": ["ipa"]}])
        self.assertEqual(profile["saves"], [profile["folders"]["saves"][0]["path"]])
        data = self.root/"managed á"/"recompdata"
        env = dict(os.environ, RECOMPLAUNCHER="1", RECOMPLAUNCHER_DATA=str(data))
        start = profile["start"]
        args = [arg.replace("{input:game}", str(self.path)) for arg in start["args"]]

        def analyze(extra):
            return subprocess.run([OUT/start["program"][0], *args, *extra, "--analyze-only"],
                                  cwd=self.root, env=env, capture_output=True, timeout=20)

        fixture(self.path)
        before = self.path.read_bytes()
        for setting in profile["settings"]:
            self.assertEqual(setting["in"], "args")
            choices = [c["args"] for c in setting.get("choices", [])]
            if "slider" in setting:
                choices = [[a.replace("{value}", str(setting["slider"][k])) for a in setting["args"]]
                           for k in ("min", "max")]
            for flags in choices:
                result = analyze(flags)
                self.assertEqual(result.returncode, 0, (flags, result.stderr))
        self.assertEqual(before, self.path.read_bytes())
        self.assertTrue((data/"reports/ipa-analysis.json").is_file())
        self.assertTrue(any((data/"logs").glob("*.log")))
        self.assertFalse((self.root/"reports").exists())
        self.assertFalse((data/"config").exists())
        fixture(self.path, thin(encrypted=1))
        self.assertEqual(analyze([]).returncode, 3)
        self.assertIn("3", profile["exit_codes"])
        env["RECOMPLAUNCHER_DATA"] = "relative"
        self.assertEqual(analyze([]).returncode, 1)

    def test_launcher_and_settings(self):
        executable = self.root/"SwordAndPokerRecomp.exe"
        shutil.copyfile(OUT/executable.name, executable)
        config = self.root/"config/settings.bin"
        config.parent.mkdir()
        config.write_bytes(b"bad")
        ui.launcher(executable, 100)
        config.write_bytes(b"0 37 1 0 1\n" + str(self.path).encode("utf-16-le"))
        ui.launcher(executable, 37)
        data = self.root/"recompdata"
        (data/"config").mkdir(parents=True)
        (data/"config/settings.bin").write_bytes(b"1 28 0 0 1\n" + str(self.path).encode("utf-16-le"))
        for mode in ("desktop", "bigpicture"):
            env = dict(os.environ, RECOMPLAUNCHER="1", RECOMPLAUNCHER_DATA=str(data), RECOMPLAUNCHER_MODE=mode)
            ui.launcher(executable, 28, env=env, fullscreen=mode == "bigpicture")
        ui.launcher(executable, 37, fullscreen=False)

    def test_reports_and_log(self):
        fixture(self.path)
        log = self.root/"nested"/"host.log"
        result = self.host("--ipa", self.path, "--analyze-only", "--log-file", log)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Fiction", (self.root/"reports/ipa-analysis.md").read_text(encoding="utf8"))
        self.assertTrue((self.root/"reports/compatibility-matrix.md").exists())
        self.assertRegex(log.read_text(encoding="utf8"), r"\d{4}-\d\d-\d\d.*Inspection")
        before = self.path.read_bytes()
        self.assertNotEqual(self.host("--ipa", self.path, "--log-file", self.path).returncode, 0)
        self.assertEqual(before, self.path.read_bytes())

    def test_refusal(self):
        fixture(self.path, thin(encrypted=1))
        self.assertEqual(self.host("--ipa", self.path, "--log-file", "deny.log").returncode, 3)
        data = json.loads((self.root/"reports/ipa-analysis.json").read_text())
        self.assertTrue(data["slices"][0]["encrypted"])
        fixture(self.path, bundle="org.example.other")
        self.assertEqual(self.host("--ipa", self.path, "--log-file", "deny.log").returncode, 3)

    def test_runtime(self):
        runtime = OUT/"runtime"
        result = subprocess.run([runtime/"touchHLE.exe", "--help"], cwd=self.root,
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"touchHLE", result.stderr+result.stdout)
        self.assertTrue((runtime/"touchHLE_dylibs/libgcc_s.1.dylib").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
