#!/usr/bin/env python3
"""The Ubuntu packages Qt's xcb plugin needs, against the ones the recipe says (``PLUGIN_PACKAGES``): a new Qt that
needs another one fails its build, not a consumer's.

    python3 check_xcb_packages.py <install folder of Qt> <package>...

What the libraries of every GUI program (Qt6Gui and the ones below it) need too is left out: not the plugin's.
"""

import re
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

XCB = ("lib/libQt6XcbQpa.so.6", "plugins/platforms/libqxcb.so", "plugins/xcbglintegrations/*.so")
EVERY_PROGRAM = ("lib/libQt6Core.so.6", "lib/libQt6Gui.so.6", "lib/libQt6DBus.so.6")


def _said(*command: str) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def needed(file: Path) -> dict[str, Path]:
    """The system libraries ``file`` itself names, each with its file; ``SystemExit``: one that is not there."""
    names = set(re.findall(r"NEEDED\s+(\S+)", _said("objdump", "-p", str(file))))
    found = dict(re.findall(r"(\S+) => (/\S+)", _said("ldd", str(file))))
    system = {name for name in names if not name.startswith(("libQt6", "ld-linux"))}
    absent = sorted(system - found.keys())
    if absent:
        raise SystemExit(f"{file}: {', '.join(absent)} not found on this machine")
    return {name: Path(found[name]) for name in system}


def package_of(library: Path) -> str:
    """Its Debian package: dpkg knows a file by the path it was installed with, under ``/usr`` or not."""
    for path in dict.fromkeys((library, library.resolve())):
        for candidate in (str(path), "/usr" + str(path), str(path).removeprefix("/usr")):
            done = subprocess.run(["dpkg-query", "-S", candidate], check=False, capture_output=True, text=True)
            if done.returncode == 0:
                return done.stdout.split(":")[0]
    raise SystemExit(f"{library}: of no Debian package")


def packages(install: Path, patterns: Iterable[str]) -> set[str]:
    found: set[str] = set()
    for pattern in patterns:
        files = sorted(install.glob(pattern))
        if not files:
            raise SystemExit(f"no {pattern} in {install}")
        found |= {package_of(library) for file in files for library in needed(file).values()}
    return found


def main(argv: list[str]) -> int:
    install, said = Path(argv[0]), set(argv[1:])
    wanted = packages(install, XCB) - packages(install, EVERY_PROGRAM)
    print(f"the xcb plugin needs: {' '.join(sorted(wanted))}")
    for name in sorted(said - wanted):
        print(f"said and not needed: {name}")
    missing = sorted(wanted - said)
    if missing:
        print(f"not said in PLUGIN_PACKAGES of csqt6_project.py: {' '.join(missing)}", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
