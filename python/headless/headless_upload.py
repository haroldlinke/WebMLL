# Datei-Version: 1.06 (2026-12-04) - headless_upload.py
# Name: headless_upload.py
# Path: headless/headless_upload.py
# Version: 1.06
# Last Update: 2026-12-04
# Author: Harold Linke, moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.06 2026-12-04 moosbewohner: Gemeinsamer M08-Upload auf 6.05; Pico-mbed, Fortschrittsanzeige und Originalkorrekturen erhalten.
"""Ein gemeinsamer Prozess- und PlatformIO-Unterbau; M08 steuert die Fachabläufe."""  # v1.06
import codecs  # v1.06
import logging  # v1.06
import configparser  # v1.06
import tempfile  # v1.06
from contextlib import contextmanager  # v1.06
import os  # v1.06
import json  # v1.06
import shlex  # v1.06
import signal  # v1.06
import subprocess  # v1.06
from pathlib import Path  # v1.06
from threading import Timer, RLock  # v1.06


class UploadCancelled(ValueError):  # v1.06
    pass  # v1.06


class UploadTimeout(ValueError):  # v1.06
    pass  # v1.06


class PlatformIOJob(str):  # v1.06
    """Stringkompatibel für VBA-Port, aber Ausführung mit argv ohne Shell/cd/Quoting-Tricks."""  # v1.06
    def __new__(cls, pio, project, environment, *, port="", upload=True, nobuild=False, transport="usb", password="", host_port=32323):  # v1.06
        if transport == "wlan" and environment != "esp32":  # v1.06
            raise ValueError("WLAN-Upload wird für dieses Board nicht unterstützt.")  # v1.06
        argv = [str(pio), "run", "--project-dir", str(Path(project).resolve()), "-e", str(environment)]  # v1.06
        if upload:  # v1.06
            if nobuild:  # v1.06
                argv += ["--disable-auto-clean", "-t", "nobuild"]  # v1.06
            argv += ["-t", "upload"]  # v1.06
            if port:  # v1.06
                argv += ["--upload-port", str(port)]  # v1.06
        display = subprocess.list2cmdline(argv) if os.name == "nt" else shlex.join(argv)  # v1.06
        obj = str.__new__(cls, display)  # v1.06
        obj.argv = tuple(argv)  # v1.06
        obj.project = str(Path(project).resolve())  # v1.06
        obj.environment_vars = os.environ.copy()  # v1.06
        obj.secrets = (password,) if password else ()  # v1.06
        obj.pio, obj.board_environment = str(pio), environment  # v1.06
        obj.transport, obj.upload = transport, upload  # v1.06
        if transport == "wlan":  # v1.06
            obj.environment_vars.pop("PLATFORMIO_UPLOAD_PROTOCOL", None)  # v1.06
            obj.environment_vars["PLATFORMIO_UPLOAD_FLAGS"] = "\n".join(["--auth=" + password, "-P", str(host_port)])  # v1.06
        elif environment == "esp32":  # v1.06
            obj.environment_vars.pop("PLATFORMIO_UPLOAD_PROTOCOL", None)  # v1.06
            obj.environment_vars["PLATFORMIO_UPLOAD_FLAGS"] = ""  # v1.06
        return obj  # v1.06


_run_lock = RLock()  # v1.06

_current = {"proc": None, "cancelled": False}  # v1.06


def _kill_tree(proc):  # v1.06
    if proc is None or proc.poll() is not None:  # v1.06
        return  # v1.06
    try:  # v1.06
        if os.name == "nt":  # v1.06
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))  # v1.06
        else:  # v1.06
            group = os.getpgid(proc.pid)  # v1.06
            if group == proc.pid:  # v1.06
                os.killpg(group, signal.SIGTERM)  # v1.06
                try:  # v1.06
                    proc.wait(timeout=3)  # v1.06
                except subprocess.TimeoutExpired:  # v1.06
                    os.killpg(group, signal.SIGKILL)  # v1.06
            else:  # v1.06
                proc.terminate()  # v1.06
    except ProcessLookupError:  # v1.06
        pass  # v1.06
    except Exception:  # v1.06
        try:  # v1.06
            proc.kill()  # v1.06
        except Exception:  # v1.06
            pass  # v1.06


def cancel_running():  # v1.06
    """Beendet den gerade laufenden Build- oder Flash-Vorgang. True, wenn einer lief."""  # v1.06
    if _current.get("sequence") and (_current.get("proc") is None or _current["proc"].poll() is not None):  # v1.06
        _current["cancelled"] = True  # v1.06
        return True  # v1.06
    proc = _current.get("proc")  # v1.06
    if proc is None or proc.poll() is not None:  # v1.06
        return False  # v1.06
    _current["cancelled"] = True  # v1.06
    _kill_tree(proc)  # v1.06
    return True  # v1.06


@contextmanager  # v1.06
def upload_configuration(command):  # v1.06
    """Protokoll als echte PlatformIO-Option, ohne die Projektdatei oder Passwörter zu speichern."""  # v1.06
    path = None  # v1.06
    original = getattr(command, "argv", None)  # v1.06
    try:  # v1.06
        if isinstance(command, PlatformIOJob) and command.board_environment == "esp32" and command.upload:  # v1.06
            ini = Path(command.project) / "platformio.ini"  # v1.06
            if ini.is_file():  # v1.06
                config = configparser.ConfigParser(interpolation=None, strict=False)  # v1.06
                config.read(ini, encoding="utf-8-sig")  # v1.06
                section = "env:" + command.board_environment  # v1.06
                if not config.has_section(section):  # v1.06
                    config.add_section(section)  # v1.06
                config.set(section, "upload_protocol", "espota" if command.transport == "wlan" else "esptool")  # v1.06
                # Existing config may contain secrets; keep the temporary copy private and remove it after use.  # v1.06
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", prefix=".mll-upload-", suffix=".ini", dir=command.project, delete=False) as handle:  # v1.06
                    path = Path(handle.name)  # v1.06
                    config.write(handle)  # v1.06
                try:  # v1.06
                    os.chmod(path, 0o600)  # v1.06
                except OSError:  # v1.06
                    pass  # v1.06
                command.argv = tuple(command.argv) + ("--project-conf", str(path))  # v1.06
        yield command  # v1.06
    finally:  # v1.06
        if path is not None:  # v1.06
            command.argv = original  # v1.06
            path.unlink(missing_ok=True)  # v1.06


class UploadPipeline(str):  # v1.06
    def __new__(cls, steps, *, project):  # v1.06
        steps = tuple(steps)  # v1.06
        obj = super().__new__(cls, " && ".join(str(step) for step in steps))  # v1.06
        obj.steps, obj.project = steps, str(Path(project).resolve())  # v1.06
        return obj  # v1.06


def run_streaming(command, report, timeout=900, secrets=(), *, cwd=None, env=None, on_process=None):  # v1.06
    with _run_lock, upload_configuration(command):  # v1.06
        if isinstance(command, UploadPipeline):  # v1.06
            _current.update(sequence=True, cancelled=False)  # v1.06
            try:  # v1.06
                if getattr(command, "intro", ""):  # v1.06
                    report(command.intro + "\n")  # v1.06
                for step in command.steps:  # v1.06
                    if _current["cancelled"]:  # v1.06
                        raise UploadCancelled("Der Vorgang wurde abgebrochen.")  # v1.06
                    result = run_streaming(step, report, timeout, secrets, cwd=command.project, env=env, on_process=on_process)  # v1.06
                    if result:  # v1.06
                        return result  # v1.06
                return 0  # v1.06
            finally:  # v1.06
                _current["sequence"] = False  # v1.06
        if getattr(command, "intro", ""):  # v1.06
            report(command.intro + "\n")  # v1.06
        return _run_streaming(command, report, timeout, secrets, cwd=cwd, env=env, on_process=on_process)  # v1.06


def _run_streaming(command, report, timeout=900, secrets=(), *, cwd=None, env=None, on_process=None):  # v1.06
    """Wie subprocess.run mit Ausgabe, aber zeilenweise: jede Zeile geht sofort an report (Geheimnisse maskiert).
    Rueckgabe: Rueckgabewert des Programms. Bei Abbruch ValueError, bei Zeitueberschreitung ebenfalls."""  # v1.00  # v1.02  # v1.03  # v1.04  # v1.05
    if not _current.get("sequence"):  # v1.06
        _current["cancelled"] = False  # v1.06
    secrets = [s for s in secrets if s]  # v1.06
    if isinstance(command, PlatformIOJob):  # v1.06
        cwd, env, secrets = command.project, command.environment_vars, tuple(secrets) + command.secrets  # v1.06
        command = list(command.argv)  # v1.06
    secrets = [value for value in secrets if value]  # v1.06
    env = dict(os.environ if env is None else env)  # v1.06
    env["PYTHONIOENCODING"] = "utf-8"  # v1.06: gleiche Protokollkodierung auf allen Plattformen  # v1.06
    env.setdefault("PLATFORMIO_FORCE_ANSI", "true")  # v1.06
    kwargs = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)} if os.name == "nt" else {"start_new_session": True}  # v1.06
    proc = subprocess.Popen(command, cwd=cwd, env=env, shell=isinstance(command, str), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kwargs)  # v1.06
    _current["proc"] = proc  # v1.06
    if on_process is not None:  # v1.06
        on_process(proc)  # v1.06
    timed_out = []  # v1.06

    def on_timeout():  # v1.06
        timed_out.append(True)  # v1.06
        _kill_tree(proc)  # v1.06
    timer = Timer(timeout, on_timeout)  # v1.06
    timer.daemon = True  # v1.06
    timer.start()  # v1.06
    try:  # v1.06
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")  # v1.06
        pending = ""  # v1.06
        def emit(part):  # v1.06
            for secret in secrets:  # v1.06
                part = part.replace(secret, "********")  # v1.06
            if part:  # v1.06
                report(part)  # v1.06
        while True:  # v1.06
            chunk = proc.stdout.read1(4096)  # v1.06
            if not chunk:  # v1.06
                break  # v1.06
            pending += decoder.decode(chunk)  # v1.06
            cut = max(pending.rfind("\n"), pending.rfind("\r"))  # v1.06
            if cut >= 0:  # v1.06
                part, pending = pending[:cut + 1], pending[cut + 1:]  # v1.06
                emit(part)  # v1.06
        pending += decoder.decode(b"", final=True)  # v1.06
        emit(pending)  # v1.06
        proc.wait()  # v1.06
    except BaseException:  # v1.06
        _kill_tree(proc)  # v1.06
        proc.wait()  # v1.06
        raise  # v1.06
    finally:  # v1.06
        timer.cancel()  # v1.06
        _current["proc"] = None  # v1.06
        try:  # v1.06
            proc.stdout.close()  # v1.06
        except Exception:  # noqa: BLE001  # v1.06
            pass  # v1.06
    if _current["cancelled"]:  # v1.06
        raise UploadCancelled("Der Vorgang wurde abgebrochen.")  # v1.06
    if timed_out:  # v1.06
        raise UploadTimeout("Der Vorgang hat zu lange gedauert und wurde beendet.")  # v1.06
    return proc.returncode  # v1.06


def platformio_project_options(pio, project):  # v1.06
    """Aufgeloeste Projektoptionen der verwendeten PlatformIO-Laufzeit, ohne Geheimnisse zu protokollieren."""  # v1.06
    import json  # v1.06
    result = subprocess.run([str(pio), "project", "config", "--project-dir", str(project), "--json-output"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)  # v1.06
    try:  # v1.06
        if result.returncode:  # v1.06
            raise ValueError()  # v1.06
        sections = dict(json.loads(result.stdout))  # v1.06
        return dict(sections.get("platformio", []))  # v1.06
    except (ValueError, TypeError, KeyError):  # v1.06
        raise ValueError("Die PlatformIO-Build-Pfade konnten nicht ermittelt werden.") from None  # v1.06


def platformio_build_directory(pio, project, environment="esp32"):  # v1.06
    """PlatformIO resolves ini interpolation and PLATFORMIO_* directory overrides."""  # v1.06
    import json  # v1.06
    project = Path(project).resolve()  # v1.06
    options = platformio_project_options(pio, project)  # v1.06
    try:  # v1.06
        workspace = Path(options.get("workspace_dir") or os.getenv("PLATFORMIO_WORKSPACE_DIR") or project / ".pio").expanduser()  # v1.06
        build = Path(options.get("build_dir") or os.getenv("PLATFORMIO_BUILD_DIR") or workspace / "build").expanduser()  # v1.06
        if not build.is_absolute():  # v1.06
            build = project / build  # v1.06
        return build / environment  # v1.06
    except (ValueError, TypeError, KeyError):  # v1.06
        # Never log config JSON: it may contain WLAN or OTA credentials.  # v1.06
        raise ValueError("Die PlatformIO-Build-Pfade konnten nicht ermittelt werden.") from None  # v1.06




def platformio_packages(pio=None, project=None):  # v1.06
    if pio is None:  # v1.06
        from headless import headless_pio_cache as cache  # v1.06
        return Path(os.getenv("PLATFORMIO_PACKAGES_DIR") or (Path(cache.core_dir()) / "packages"))  # v1.06
    import json  # v1.06
    project = Path(project).resolve() if project is not None else Path.cwd()  # v1.06: dieselbe Projektkonfiguration wie beim Build  # v1.06
    if (project / "platformio.ini").is_file():  # v1.06
        options = platformio_project_options(pio, project)  # v1.06
    else:  # v1.06: fertige OTA-Datei braucht keinen vorherigen Build  # v1.06
        return platformio_packages()  # v1.06: Original-Kernordner ohne Projektkonfiguration
        # options = {}  # v1.06 (entfallen)
        # project = Path(pio).resolve().parent  # v1.06
    if options.get("packages_dir") or os.getenv("PLATFORMIO_PACKAGES_DIR"):  # v1.06
        return Path(options.get("packages_dir") or os.getenv("PLATFORMIO_PACKAGES_DIR")).expanduser()  # v1.06
    result = subprocess.run([str(pio), "system", "info", "--json-output"], cwd=str(project), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)  # v1.06
    try:  # v1.06
        if result.returncode:  # v1.06
            raise ValueError()  # v1.06
        core = json.loads(result.stdout)["core_dir"]["value"]  # v1.06
        if not isinstance(core, str) or not core.strip():  # v1.06
            raise ValueError()  # v1.06
        return Path(core) / "packages"  # v1.06
    except (ValueError, TypeError, KeyError):  # v1.06
        raise ValueError("Die PlatformIO-Werkzeugpfade konnten nicht ermittelt werden.") from None  # v1.06
