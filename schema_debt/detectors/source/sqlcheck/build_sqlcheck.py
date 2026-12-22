#!/usr/bin/env python3
"""Compile SQLCheck for all supported systems.

Usage:
    python -m pip install ziglang==0.17.1
    python build_sqlcheck.py

The compiled programs are already in ../../vendor/sqlcheck/bin, so this is needed only to verify or
repeat the build. The Zig compiler builds all targets from one machine, and the
programs are statically linked, so they need nothing else to run.
"""
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
VENDOR = PROJECT_DIR.parent.parent / "vendor" / "sqlcheck"
SOURCES = VENDOR / "src"
OUTPUT = VENDOR / "bin"
TARGETS = {
    "sqlcheck-windows-x86_64.exe": "x86_64-windows-gnu",
    "sqlcheck-linux-x86_64": "x86_64-linux-musl",
    "sqlcheck-linux-aarch64": "aarch64-linux-musl",
    "sqlcheck-macos-x86_64": "x86_64-macos",
    "sqlcheck-macos-aarch64": "aarch64-macos",
}


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, target in TARGETS.items():
        print("Building {}...".format(name))
        subprocess.check_call([
            sys.executable, "-m", "ziglang", "c++", "-target", target, "-std=c++11", "-O2",
            "-Wno-everything", "-I", str(SOURCES), "-I", str(SOURCES / "include"),
            "-I", str(PROJECT_DIR / "gflags_shim"), "-o", str(OUTPUT / name),
            str(SOURCES / "main.cpp"), str(SOURCES / "checker.cpp"), str(SOURCES / "configuration.cpp"),
            str(SOURCES / "list.cpp"),
        ])
    for path in OUTPUT.glob("*.pdb"):
        path.unlink()


if __name__ == "__main__":
    main()
