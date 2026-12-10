"""Shared paths and copy helpers for the STM32CubeIDE extraction."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CUBEIDE = (
    REPO_ROOT
    / "STM32Cube-IDE"
    / "stm32cubeide-2.3.0-29909-20261112-1330-x86_64"
    / "opt"
    / "st"
    / "stm32cubeide_2.3.0"
)
MANIFESTS = REPO_ROOT / "manifests"
LICENSE_NAMES = {
    "license",
    "licence",
    "copying",
    "copyright",
    "notice",
    "about.html",
    "license.txt",
    "license.md",
}

BOARD_RE = re.compile(
    r"(NUCLEO-[A-Z0-9]+(?:-[A-Z0-9]+)?|STM32[A-Z0-9]+-(?:DK|EVAL|DISCO))",
    re.IGNORECASE,
)
CHIP_RE = re.compile(r"(STM32[A-Z][0-9][0-9A-Z]{2,})", re.IGNORECASE)

COMPONENTS: tuple[tuple[str, str, str], ...] = (
    (
        "gnu-tools-for-stm32",
        "toolchains/gcc",
        "gcc",
    ),
    (
        "cubeprogrammer.linux64",
        "tools/STM32CubeProgrammer",
        "cubeprogrammer",
    ),
    (
        "stlink-gdb-server.linux64",
        "tools/ST-LINK_gdbserver",
        "stlink-gdb-server",
    ),
    (
        "openocd.linux64",
        "tools/OpenOCD",
        "openocd",
    ),
)


def cubeide_root() -> Path:
    override = os.environ.get("CUBEIDE_ROOT")
    root = Path(override) if override else DEFAULT_CUBEIDE
    if not root.is_dir():
        raise SystemExit(f"CUBEIDE_ROOT is not a directory: {root}")
    return root


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_license_file(path: Path) -> bool:
    return path.name.lower() in LICENSE_NAMES


def plugin_dirs(root: Path) -> list[Path]:
    plugins = root / "plugins"
    if not plugins.is_dir():
        raise SystemExit(f"no plugins directory under {root}")
    return sorted(path for path in plugins.iterdir() if path.is_dir())


def match_component(plugin_name: str) -> tuple[str, str] | None:
    for needle, destination, component in COMPONENTS:
        if needle in plugin_name and plugin_name.endswith(".jar") is False:
            if ".linux64" in needle or "gnu-tools-for-stm32." in plugin_name:
                if needle == "gnu-tools-for-stm32" and ".linux64_" not in plugin_name:
                    continue
                return destination, component
    return None


def example_bucket(relative: Path) -> str | None:
    parts = relative.parts
    if "Examples" not in parts and "Applications" not in parts:
        return None
    text = "/".join(parts)
    board = BOARD_RE.search(text)
    if board:
        return board.group(1).upper()
    chip = CHIP_RE.search(text)
    if chip:
        return chip.group(1).upper()
    return "unclassified"


def write_origin(
    destination: Path,
    component: str,
    original: Path,
    license_files: list[str],
) -> None:
    payload = {
        "component": component,
        "vendor": "STMicroelectronics",
        "upstream": "STM32CubeIDE",
        "upstream_version": "2.3.0",
        "component_version": None,
        "original_path": str(original),
        "destination_path": str(destination.relative_to(REPO_ROOT)),
        "license_files": license_files,
        "license_status": "found" if license_files else "unknown",
        "redistribution_status": "pending-review",
        "modified": False,
    }
    (destination / "ORIGIN.json").write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )


def copy_tree(source: Path, destination: Path) -> int:
    count = 0
    for dirpath, dirnames, filenames in os.walk(source):
        dirnames.sort()
        filenames.sort()
        current = Path(dirpath)
        relative = current.relative_to(source)
        target_dir = destination / relative
        target_dir.mkdir(parents=True, exist_ok=True)
        for name in filenames:
            src = current / name
            if src.is_symlink():
                link = target_dir / name
                if link.exists() or link.is_symlink():
                    link.unlink()
                link.symlink_to(os.readlink(src))
            else:
                shutil.copy2(src, target_dir / name)
            count += 1
    return count
