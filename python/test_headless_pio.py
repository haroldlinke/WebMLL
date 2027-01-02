# Datei-Version: 1.01 (2027-01-02) - test_headless_pio.py
# ----------------------------------------------------------------------------------------------
# Name:           test_headless_pio.py
# Path:           test_headless_pio.py
# Version:        1.01
# Last Update:    2027-01-02
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2027-01-02  Vermischte FastLED-Kopie im Build-Ordner (remove_mixed_fastled). Klasse MixedFastLEDTests
#   1.00  2026-12-28  Neu: PlatformIO finden und aufrufen an einer Stelle (Issue 65, Schritt 2)
# ----------------------------------------------------------------------------------------------
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from headless import headless_pio as PIO
from headless import headless_process as HP
from headless import headless_zugziel as ZZ

ROOT = Path(__file__).parent


def touch(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("")
    return str(path)


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        patches = [mock.patch.object(PIO.os.path, "expanduser", side_effect=lambda p: str(p).replace("~", str(self.home), 1)),
                   mock.patch.object(PIO.headless_pio_cache, "core_dir", side_effect=lambda: str(self.home / "kern")),
                   mock.patch.object(PIO.shutil, "which", return_value=None),
                   mock.patch.dict(os.environ)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        for key in (*PIO.WORKSPACE_KEYS, "PLATFORMIO_PACKAGES_DIR", "MLL_PIO_HOME"):
            os.environ.pop(key, None)


class FindTests(Base):
    def names(self, penv):
        return Path(penv) / ("Scripts/pio.exe" if os.name == "nt" else "bin/pio")

    def test_nothing_installed(self):
        self.assertEqual(PIO.find(), "")
        with self.assertRaisesRegex(ValueError, "nicht gefunden"):
            PIO.command(PIO.find())

    def test_order(self):
        kern = touch(self.names(self.home / "kern/penv"))
        self.assertEqual(PIO.find(), kern)                                  # zum Beispiel C:\.platformio
        user = touch(self.names(self.home / ".platformio/penv"))
        self.assertEqual(PIO.find(), user)
        own = touch(self.home / "vorn" / ("pio.exe" if os.name == "nt" else "pio"))
        self.assertEqual(PIO.find([str(self.home / "vorn")]), own)

    def test_search_path_is_last(self):
        PIO.shutil.which.return_value = "/usr/bin/pio"
        self.assertEqual(PIO.find(), "/usr/bin/pio")


class CommandTests(Base):
    def test_cmd_file_is_bypassed(self):
        python = touch(self.home / "penv/Scripts/python.exe")
        self.assertEqual(PIO.command(str(self.home / "penv/mll_bin/pio.cmd")), [python, "-m", "platformio"])

    def test_other_forms(self):
        self.assertEqual(PIO.command("/usr/bin/pio"), ["/usr/bin/pio"])
        self.assertEqual(PIO.command(["python", "-m", "platformio"]), ["python", "-m", "platformio"])

    def test_tools(self):
        with self.assertRaisesRegex(ValueError, "espota.py fehlt"):
            PIO.espota()
        with self.assertRaisesRegex(ValueError, "esptool.py fehlt"):
            PIO.esptool("/usr/bin/pio")
        packages = self.home / "pakete"
        os.environ["PLATFORMIO_PACKAGES_DIR"] = str(packages)
        script = touch(packages / PIO.FRAMEWORK_ESP32 / "tools/espota.py")
        self.assertEqual(PIO.espota(), [sys.executable, script])


class WorkspaceTests(Base):
    def test_default_stays_in_the_project(self):
        self.assertEqual(PIO.environ("zugzielanzeiger", {"PATH": "x"}), {"PATH": "x"})
        self.assertEqual(PIO.build_dir("/p", "esp32"), Path("/p/.pio/build/esp32"))

    def test_shared_workspace_is_split(self):
        shared = str(self.home / "gemeinsam")
        os.environ["PLATFORMIO_WORKSPACE_DIR"] = shared
        lichtmaschine = PIO.build_dir("/p", "esp32")
        zugziel = PIO.build_dir("/z", "esp32", env=ZZ.pio_env())
        self.assertEqual(lichtmaschine, Path(shared) / "build/esp32")
        self.assertEqual(zugziel, Path(shared) / "zugzielanzeiger/build/esp32")
        self.assertEqual(os.environ["PLATFORMIO_WORKSPACE_DIR"], shared)    # die Umgebung des Programms bleibt

    def test_build_and_library_folder_are_split_too(self):
        env = PIO.environ("z", {"PLATFORMIO_BUILD_DIR": "b", "PLATFORMIO_LIBDEPS_DIR": "l"})
        self.assertEqual(PIO.build_dir("/p", "esp32", env=env), Path("/p/b/z/esp32"))
        self.assertEqual(env["PLATFORMIO_LIBDEPS_DIR"], os.path.join("l", "z"))

    def test_command_gets_the_environment(self):
        os.environ["PLATFORMIO_WORKSPACE_DIR"] = "W"
        out = []
        HP.run([sys.executable, "-c", "import os; print(os.environ['PLATFORMIO_WORKSPACE_DIR'], os.environ['PYTHONIOENCODING'])"], out.append, env=ZZ.pio_env())
        self.assertEqual("".join(out).split(), [os.path.join("W", "zugzielanzeiger"), "utf-8"])

    def test_zugziel_sends_the_file_it_built(self):
        os.environ["PLATFORMIO_WORKSPACE_DIR"] = str(self.home / "gemeinsam")
        stale = self.home / "projekt/.pio/build/esp32/firmware.bin"
        touch(stale)
        calls = []

        def stream(command, report, timeout, secrets=(), **kwargs):
            calls.append(command)
            if "run" in command:
                fresh = Path(kwargs["env"]["PLATFORMIO_WORKSPACE_DIR"]) / "build/esp32/firmware.bin"
                touch(fresh)
                fresh.write_bytes(b"\xe9neu")
            return 0
        project = {"config": {}}
        with mock.patch.object(ZZ, "ota_target", return_value="192.0.2.1"), mock.patch.object(ZZ, "prepare_project", return_value=self.home / "projekt"), \
                mock.patch.object(ZZ, "ensure_target"), mock.patch.object(ZZ, "ota_tools", return_value=["espota"]), \
                mock.patch("headless.headless_esp32_ota.run_streaming", side_effect=stream):
            self.assertEqual(ZZ.upload_wlan(project, "x", "host", "", print, pio="pio"), 0)
        self.assertEqual(Path(calls[1][-1]).read_bytes(), b"\xe9neu")


class SourceTests(unittest.TestCase):
    def test_no_second_search(self):
        """Neue Stellen fragen headless_pio, statt den Ordner von PlatformIO selbst zusammenzusetzen"""
        for name in ("headless/headless_zugziel.py", "headless/headless_esp32_ota.py", "headless/headless_app_controller.py", "proggen/M39_Simulator.py"):
            code = "\n".join(line for line in (ROOT / name).read_text(encoding="utf-8").splitlines() if not line.lstrip().startswith("#"))
            self.assertIsNone(re.search(r"which\(['\"](pio|platformio)|['\"]penv['\"]|PLATFORMIO_CORE_DIR", code), name)


class MixedFastLEDTests(Base):  # v1.01
    def library(self, name, extra=0, version=None):
        folder = self.home / ".pio/libdeps/esp32" / name
        for number in range(PIO.FASTLED_SRC_FILES + extra):
            touch(folder / "src/fl" / ("%d.h" % number))
        touch(folder / "src/.DS_Store")
        (folder / "library.json").write_text('{"version": "%s"}' % (version or PIO.FASTLED_VERSION))
        return folder

    def test_only_mixed_copies_are_removed(self):
        clean, mixed, partial = self.library("FastLED"), self.library("FastLED@3.9.13", extra=5), self.library("FastLED@b", extra=-1)
        other = self.library("FastLED@3.10.10", extra=9, version="3.10.10")
        with self.assertLogs("headless.headless_pio", "WARNING"):
            removed = PIO.remove_mixed_fastled(self.home)
        self.assertEqual(sorted(removed), sorted([str(mixed), str(partial)]))
        self.assertTrue(clean.exists() and other.exists())
        self.assertFalse(mixed.exists() or partial.exists())
        self.assertEqual(PIO.remove_mixed_fastled(self.home), [])

    def test_missing_folder_and_broken_json(self):
        self.assertEqual(PIO.remove_mixed_fastled(self.home), [])
        folder = self.library("FastLED", extra=5)
        (folder / "library.json").write_text("{")
        self.assertEqual(PIO.remove_mixed_fastled(self.home), [])

    def test_locked_copy_is_reported(self):
        folder = self.library("FastLED", extra=5)
        with mock.patch.object(PIO.shutil, "rmtree"), self.assertLogs("headless.headless_pio", "WARNING") as log:
            self.assertEqual(PIO.remove_mixed_fastled(self.home), [])
        self.assertIn(str(folder), log.output[0])

    def test_version_matches_platformio_ini(self):
        """Wer FastLED anhebt, muss auch die Zahl der Dateien anpassen"""
        code = (ROOT / "proggen/M08_ARDUINO.py").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"^    VBFiles.*fastled/FastLED@=([\d.]+)", code, re.M)), {PIO.FASTLED_VERSION})
        public = (ROOT / "proggen/M02_Public.py").read_text(encoding="utf-8")
        self.assertIn("FASTLED_VERSION_ESP32S3 = '%s'" % PIO.FASTLED_VERSION, public)

    def test_both_builds_check(self):
        for name in ("proggen/M08_ARDUINO.py", "headless/headless_esp32_ota.py"):
            self.assertIn("headless_pio.remove_mixed_fastled(", (ROOT / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
