#!/usr/bin/env python3
"""Compare extracted files with the upstream tree and probe relocated tools."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from cubeide import MANIFESTS, REPO_ROOT, sha256_file


def verify_extraction() -> None:
    files = MANIFESTS / "files.tsv"
    if not files.is_file():
        raise SystemExit("manifests/files.tsv is missing; run make extract")
    lines = files.read_text(encoding="utf-8").splitlines()[1:]
    for line in lines:
        source_rel, dest_rel, digest, _component = line.split("\t")
        destination = REPO_ROOT / dest_rel
        if not destination.is_file():
            raise SystemExit(f"missing extracted file {dest_rel}")
        actual = sha256_file(destination)
        if actual != digest:
            raise SystemExit(f"checksum mismatch {dest_rel}")
        upstream = os.environ.get("CUBEIDE_ROOT")
        if upstream:
            source = Path(upstream) / source_rel
            if source.is_file() and sha256_file(source) != digest:
                raise SystemExit(f"upstream changed {source_rel}")
    print(f"verify-extraction: {len(lines)} files match manifests/files.tsv")


def run(command: list[str]) -> None:
    print("+", " ".join(command))
    completed = subprocess.run(command, check=False, text=True)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


def verify_tools() -> None:
    gcc = REPO_ROOT / "toolchains" / "gcc" / "bin" / "arm-none-eabi-gcc"
    programmer = REPO_ROOT / "tools" / "STM32CubeProgrammer" / "bin" / "STM32_Programmer_CLI"
    gdbserver = REPO_ROOT / "tools" / "ST-LINK_gdbserver" / "bin" / "ST-LINK_gdbserver"
    openocd = REPO_ROOT / "tools" / "OpenOCD" / "bin" / "openocd"
    if not gcc.is_file():
        raise SystemExit(f"compiler not extracted: {gcc}")
    env = os.environ.copy()
    env["PATH"] = str(gcc.parent)
    for tool in (gcc, programmer, gdbserver, openocd):
        if not tool.is_file():
            print(f"absent: {tool.relative_to(REPO_ROOT)}")
            continue
        listed = subprocess.run(
            ["ldd", str(tool)],
            check=False,
            capture_output=True,
            text=True,
        )
        if "STM32Cube-IDE" in listed.stdout:
            raise SystemExit(f"{tool} still links an STM32Cube-IDE path")
        print(f"ldd {tool.relative_to(REPO_ROOT)}: no STM32Cube-IDE path")
    run([str(gcc), "--version"])
    run([str(gcc), "-print-search-dirs"])
    run([str(gcc), "-print-sysroot"])
    run([str(gcc), "-print-multi-lib"])
    run([str(gcc), "-print-libgcc-file-name"])


def main() -> None:
    mode = os.environ.get("VERIFY_MODE", "extraction")
    if mode == "tools":
        verify_tools()
    else:
        verify_extraction()


if __name__ == "__main__":
    main()
