#!/usr/bin/env python3
"""Clone tinyasr, build it as a shared library and copy it to ./engine/.
Needs: git, Rust >= 1.85 (edition 2024), and a C linker."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / ".build" / "tinyasr"
OUT = ROOT / "engine"
NAMES = {"win32": "tinyasr.dll", "darwin": "libtinyasr.dylib"}


def run(*cmd, cwd=None):
    print("$", " ".join(map(str, cmd)))
    subprocess.run(cmd, cwd=cwd, check=True)


def main():
    # pick up freshly installed Rust / Git even if this terminal predates the install
    extra = [Path.home() / ".cargo" / "bin", Path("C:/Program Files/Git/cmd")]
    os.environ["PATH"] = os.pathsep.join([str(p) for p in extra if p.exists()] + [os.environ["PATH"]])
    for tool in ("git", "cargo"):
        if not shutil.which(tool):
            hint = {"git": "https://git-scm.com/download/win",
                    "cargo": "https://rustup.rs  (on Windows also install the 'Desktop development "
                             "with C++' workload of Visual Studio Build Tools)"}[tool]
            sys.exit(f"'{tool}' not found in PATH. Install it from: {hint}\n"
                     "Then open a NEW terminal and run this script again.")
    if not SRC.exists():
        SRC.parent.mkdir(exist_ok=True)
        run("git", "clone", "--depth", "1", "https://github.com/dkaraush/tinyasr.git", SRC)
    toml = SRC / "Cargo.toml"
    text = toml.read_text()
    if "cdylib" not in text:  # we need a shared library for ctypes
        text = re.sub(r'crate-type = \[(.*?)\]', r'crate-type = [\1, "cdylib"]', text, count=1)
        toml.write_text(text)
    run("cargo", "build", "--release", "--features", "c-api", cwd=SRC)
    name = NAMES.get(sys.platform, "libtinyasr.so")
    OUT.mkdir(exist_ok=True)
    shutil.copy(SRC / "target" / "release" / name, OUT / name)
    print("Built", OUT / name)


if __name__ == "__main__":
    main()
