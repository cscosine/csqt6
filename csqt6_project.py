#!/usr/bin/env python3
"""Qt 6 (the LGPL modules) on csorchestrator 1.0, built for every platform with Qt's own configure, one configuration
(release), released as the package ``qt6``.

    csorchestrator describe
    csorchestrator generate github
"""

from csorchestrator.api import (
    Architecture,
    BuildCommand,
    BuildFolders,
    Commands,
    Compiler,
    CompilerVersion,
    Generator,
    Host,
    On,
    OsVersion,
    Project,
    Recipe,
    Triggers,
    Use,
    Variant,
    commands,
    cscmake,
)

QT = "6.12.0"
VERSION = f"{QT}-cs.2"
"""Of the release: Qt's, then our build level (a rebuild of the same Qt: the next one). Its tags, on one commit:
``v<VERSION>-rc1`` builds and publishes a candidate, ``v<VERSION>`` publishes the last one as the final."""

# The modules not built (their sources not even cloned): the ones licensed under the GPL only
# (LicenseRef-Qt-Commercial OR GPL-3.0-only in their sources, no LGPL option; checked on Qt 6.11.3 and 6.12.0), so that
# every archive is LGPL / BSD and a consumer never links a GPL-only Qt library. (Qt WebEngine and Qt PDF are released
# apart since Qt 6.12.)
# The commercial-only Qt products (Qt for MCUs, Safe Renderer, Insight, ...) are not in qt5.git: nothing to exclude.
# Kept although GPL: the tools with the Qt GPL exception (designer, qmllint/qmlls, qsb, ...): their use and their
# output do not put the GPL on the consumer.
EXCLUDED_MODULES = (
    "qtcharts",
    "qtdatavis3d",
    "qtgraphs",
    "qtquick3d",
    "qtquick3dphysics",
    "qtquicktimeline",
    "qtquickeffectmaker",
    "qtlottie",
    "qtvirtualkeyboard",
    "qtnetworkauth",
    "qtcoap",
    "qtmqtt",
    "qthttpserver",
    "qtcanvaspainter",
    "qttranslations",
)

# -skip: also at configure, in case a dependency brought one of them in at init-repository.
# -no-feature-sql-mysql, -no-feature-sql-psql: the drivers would link the client libraries the runner happens to have
# (libmysqlclient, libpq), not installed by the build nor by the consumers. SQLite (built in) and ODBC (Windows) remain.
CONFIGURE = (
    "-no-pch",
    *(word for module in EXCLUDED_MODULES for word in ("-skip", module)),
    "-no-feature-sql-mysql",
    "-no-feature-sql-psql",
    "-release",
    "-prefix",
    "{install}",
)
CONFIGURE_ON = {
    # no Wayland compositor (Qt Wayland Compositor, GPL only; the Wayland client and its plugins remain)
    Host.LINUX: ("-no-feature-wayland-server",),
    # the oldest macOS the binaries run on, the minimum of Qt 6.12 (QT_SUPPORTED_MIN_MACOS_VERSION); explicit, so that
    # it does not follow the macOS of the build machine. A consumer of Qt sets at least this value.
    Host.MACOS: ("--", "-DCMAKE_OSX_DEPLOYMENT_TARGET=14.4"),
    Host.WINDOWS: (),
}

BUILD_PACKAGES = (
    "libfontconfig1-dev",
    "libfreetype-dev",
    "libgtk-3-dev",
    "libx11-dev",
    "libx11-xcb-dev",
    "libxcb-cursor-dev",
    "libxcb-glx0-dev",
    "libxcb-icccm4-dev",
    "libxcb-image0-dev",
    "libxcb-keysyms1-dev",
    "libxcb-randr0-dev",
    "libxcb-render-util0-dev",
    "libxcb-shape0-dev",
    "libxcb-shm0-dev",
    "libxcb-sync-dev",
    "libxcb-util-dev",
    "libxcb-xfixes0-dev",
    "libxcb-xkb-dev",
    "libxcb1-dev",
    "libxext-dev",
    "libxfixes-dev",
    "libxi-dev",
    "libxkbcommon-dev",
    "libxkbcommon-x11-dev",
    "libopenjp2-7",
    "libxss-dev",
    "libudev-dev",
    "libwayland-dev",
    "libnss3-dev",
    "gperf",
    "doxygen",
    "python3-html5lib",
)

# what a consumer needs of Ubuntu to build a GUI application with this Qt and to run it: what Qt's own programs (moc,
# uic, ...), Qt6Core, Qt6Gui and Qt6DBus link, and the xcb plugin (the windows of an application on Linux), which
# nothing links. The consumers install them with the package. Complete for these: check_packages.py, on the Qt just
# built. Another plugin an application ships (e.g. the ODBC driver): that application's recipe says its packages.
RUNTIME_PACKAGES = (
    "libdbus-1-3",
    "libegl1",
    "libfontconfig1",
    "libfreetype6",
    "libglx0",
    "libharfbuzz0b",
    "libice6",
    "libopengl0",
    "libpcre2-16-0",
    "libsm6",
    "libx11-6",
    "libx11-xcb1",
    "libxcb1",
    "libxcb-cursor0",
    "libxcb-glx0",
    "libxcb-icccm4",
    "libxcb-image0",
    "libxcb-keysyms1",
    "libxcb-randr0",
    "libxcb-render0",
    "libxcb-render-util0",
    "libxcb-shape0",
    "libxcb-shm0",
    "libxcb-sync1",
    "libxcb-xfixes0",
    "libxcb-xkb1",
    "libxkbcommon-x11-0",
    "libxkbcommon0",
    "libzstd1",
    "zlib1g",
)
RUNTIME_PACKAGES_OF = {
    OsVersion.UBUNTU_22_04: ("libglib2.0-0", "libicu70", "libpng16-16"),
    OsVersion.UBUNTU_24_04: ("libglib2.0-0t64", "libicu74", "libpng16-16t64"),
    OsVersion.UBUNTU_26_04: ("libglib2.0-0t64", "libicu78", "libpng16-16t64"),
}
"""The ones with a name of their own on each Ubuntu."""


def variants() -> tuple[Variant, ...]:
    """One per system: a consumer takes the one of its system whatever its generator, gcc's for clang, MSVC 2022's for
    clang-cl and MSVC 2026 (csorchestrator's most compatible variant)."""
    linux = tuple(
        cscmake.variant(Host.LINUX, version, architecture, Compiler.GCC, Generator.NINJA)
        for version in (OsVersion.UBUNTU_22_04, OsVersion.UBUNTU_24_04, OsVersion.UBUNTU_26_04)
        for architecture in (Architecture.X64, Architecture.ARM64)
    )
    windows = cscmake.variant(
        Host.WINDOWS,
        OsVersion.WINDOWS_10,
        Architecture.X64,
        Compiler.MSVC,
        Generator.NINJA,
        compiler_version=CompilerVersion.MSVC_2022,
    )
    macos = tuple(
        cscmake.variant(Host.MACOS, version, Architecture.ARM64, Compiler.APPLE_CLANG, Generator.NINJA)
        for version in (OsVersion.MACOS_15, OsVersion.MACOS_26)
    )
    return (*linux, windows, *macos)


def qt_commands(variant: Variant) -> tuple[BuildCommand, ...]:
    assert variant.platform is not None
    host = variant.platform.host
    script = ".bat" if host is Host.WINDOWS else ""
    modules = ",".join(("default", *(f"-{module}" for module in EXCLUDED_MODULES)))
    said = (*RUNTIME_PACKAGES, *RUNTIME_PACKAGES_OF.get(variant.platform.os_version, ()))
    check_packages = commands.test("python3", "{project}/check_packages.py", "{install}", *said)
    return (
        commands.prepare(f"{{source}}/init-repository{script}", f"--module-subset={modules}"),
        commands.configure(f"{{source}}/configure{script}", *CONFIGURE, *CONFIGURE_ON[host]),
        commands.build("cmake", "--build", "."),
        commands.install("cmake", "--install", "."),
        *((check_packages,) if host is Host.LINUX else ()),
    )


def create_recipe() -> Recipe:
    p = Project("csqt6", variants=variants(), git="https://github.com/cscosine", depth=1, version=VERSION)
    qt = (
        p.repo("qt6", ref=f"v{QT}", url="https://github.com/qt/qt5.git")
        .build(Commands(qt_commands, folders=BuildFolders.SHORT))  # short: the path length limit of Windows
        .system(apt=BUILD_PACKAGES, use=Use.BUILD_ONLY)
        .system(apt=RUNTIME_PACKAGES)
        .publish(version=QT)
    )
    for ubuntu, packages in RUNTIME_PACKAGES_OF.items():
        qt.system(apt=packages, when=On(os_version=ubuntu))
    return p.recipe(
        # a push builds nothing here (hours): the weekly run, on demand, and the tag of the release
        triggers=Triggers(schedule="50 19 * * 0"),
        free_disk_space=True,
    )
