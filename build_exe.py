#!/usr/bin/env python3
"""Build your own standalone app (single .exe on Windows) with PyInstaller.

  python build_exe.py                 # app downloads models on first use
  python build_exe.py --bundle en-fa  # ship the en-fa model inside (works fully offline, +30 MB)
  python build_exe.py --bundle en-fa --bundle fa --name MyVoice --icon assets/icon.ico
  python build_exe.py --onedir        # folder build: starts faster than one-file

Run `python build_engine.py` first (it creates engine/<tinyasr library>).
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from studio import brand

ROOT = Path(__file__).resolve().parent
SEP = ";" if sys.platform == "win32" else ":"


def real_ffmpeg():
    """Path of the real ffmpeg binary, not Chocolatey's small launcher (shim)."""
    found = shutil.which("ffmpeg")
    if not found:
        return None
    p = Path(found).resolve()
    if "chocolatey" in str(p).lower() and p.parent.name.lower() == "bin" \
            and p.parent.parent.name.lower() == "chocolatey":
        real = sorted((p.parent.parent / "lib").glob("ffmpeg*/tools/**/bin/ffmpeg.exe"))
        if not real:
            sys.exit(f"--ffmpeg: {p} is only a Chocolatey shim and the real ffmpeg.exe was not found")
        return str(real[0])
    return str(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=brand.NAME.replace(" ", ""))
    ap.add_argument("--icon", default=None, help=".ico (Windows) / .icns (macOS) for the exe file")
    ap.add_argument("--bundle", action="append", default=[], help="model name to ship inside (repeatable)")
    ap.add_argument("--ffmpeg", action="store_true", help="ship ffmpeg (from PATH) inside, so mp3/mp4 work anywhere")
    ap.add_argument("--onedir", action="store_true")
    ap.add_argument("--console", action="store_true", help="keep a console window (debugging)")
    a = ap.parse_args()

    eng = ROOT / "engine"
    if not eng.exists() or not any(eng.iterdir()):
        sys.exit("engine/ is empty. Run: python build_engine.py")
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
           "--name", a.name, "--onedir" if a.onedir else "--onefile",
           "--add-binary", f"{eng}{SEP}engine",
           "--collect-submodules", "studio"]
    if not a.console:
        cmd.append("--windowed")
    icon = a.icon or (str(ROOT / brand.ICON) if (ROOT / brand.ICON).exists() else None)
    if icon:
        cmd += ["--icon", icon]
    if (ROOT / "assets").exists() and any((ROOT / "assets").iterdir()):
        cmd += ["--add-data", f"{ROOT / 'assets'}{SEP}assets"]

    if a.bundle:
        stage = ROOT / ".build" / "bundled_models"
        shutil.rmtree(stage, ignore_errors=True)
        stage.mkdir(parents=True)
        src = ROOT / ".build" / "tinyasr" / "models"
        if not src.exists():
            sys.exit("Model sources missing. Run: python build_engine.py")
        for name in a.bundle + ["silero_vad.onnx", "tinypar.tpar"]:
            f = src / (name if name.endswith((".onnx", ".tpar")) else name + ".tzf")
            f = f.with_name(f.name + ".gz")
            if not f.exists():
                sys.exit(f"model not found: {f.name}")
            shutil.copy(f, stage / f.name)
        cmd += ["--add-data", f"{stage}{SEP}models"]

    if a.ffmpeg:
        ff = real_ffmpeg()
        if not ff:
            sys.exit("--ffmpeg: ffmpeg not found in PATH")
        print(f"bundling ffmpeg: {ff} ({Path(ff).stat().st_size / 1e6:.0f} MB)")
        cmd += ["--add-binary", f"{ff}{SEP}bin"]

    cmd.append(str(ROOT / "run.py"))
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)
    out = ROOT / "dist" / (a.name if a.onedir else (a.name + (".exe" if sys.platform == "win32" else "")))
    print("\nDone:", out)


if __name__ == "__main__":
    main()
