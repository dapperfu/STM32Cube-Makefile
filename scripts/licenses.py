#!/usr/bin/env python3
"""Report license files beside each extracted component."""

from __future__ import annotations

from cubeide import REPO_ROOT, is_license_file


def main() -> None:
    roots = [
        REPO_ROOT / "toolchains" / "gcc",
        REPO_ROOT / "tools" / "STM32CubeProgrammer",
        REPO_ROOT / "tools" / "ST-LINK_gdbserver",
        REPO_ROOT / "tools" / "OpenOCD",
    ]
    missing = 0
    for root in roots:
        if not root.is_dir():
            print(f"MISSING component directory {root.relative_to(REPO_ROOT)}")
            missing += 1
            continue
        found = sorted(
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file() and is_license_file(path)
        )
        if not found:
            top = sorted(
                path.name for path in root.iterdir() if path.is_file() and is_license_file(path)
            )
            found = top
        if found:
            print(f"{root.relative_to(REPO_ROOT)}: {', '.join(found)}")
        else:
            print(f"{root.relative_to(REPO_ROOT)}: license status unknown")
    if missing:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
