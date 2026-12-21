"""What the recipe promises its consumers."""

from csorchestrator.domain.package import Package
from csorchestrator.domain.platform import Architecture, Compiler, Host, most_compatible
from csorchestrator.domain.release import is_prerelease
from csorchestrator.toolbox import cscmake

import csqt6_project as recipe


def test_every_default_variant_of_a_consumer_has_a_qt() -> None:
    """Of its own system; csorchestrator's most compatible variant, no mapping in the recipe."""
    ours = [(v.name, v.platform) for v in recipe.variants() if v.platform is not None]
    by_name = dict(ours)
    for consumer in cscmake.default_variants():
        assert consumer.platform is not None
        found = most_compatible(ours, consumer.platform)
        assert found is not None, consumer.name
        taken = by_name[found[0]]
        assert (taken.host, taken.os_version, taken.architecture) == (
            consumer.platform.host,
            consumer.platform.os_version,
            consumer.platform.architecture,
        )
        assert taken.compiler in (Compiler.GCC, Compiler.MSVC, Compiler.APPLE_CLANG)


def test_the_release() -> None:
    made = recipe.create_recipe()
    (published,) = made.published
    assert (published.repo, published.package) == ("qt6", Package.BINARIES)
    common, *of_each = published.system  # the build's own packages are not for the consumers
    assert common.apt == recipe.RUNTIME_PACKAGES
    assert [need.apt for need in of_each] == list(recipe.RUNTIME_PACKAGES_OF.values())
    assert recipe.VERSION.startswith(f"{recipe.QT}-cs.") and is_prerelease(recipe.VERSION) is ("-rc" in recipe.VERSION)


def test_every_ubuntu_says_its_own_packages() -> None:
    ubuntus = {v.platform.os_version for v in recipe.variants() if v.platform and v.platform.host is Host.LINUX}
    assert recipe.RUNTIME_PACKAGES_OF.keys() == ubuntus


def test_no_gpl_only_module_is_cloned_or_configured() -> None:
    for variant in recipe.variants():
        assert variant.platform is not None
        words = [w for c in recipe.qt_commands(variant) for w in c.words]
        subset = next(w for w in words if w.startswith("--module-subset="))
        for module in recipe.EXCLUDED_MODULES:
            assert f"-{module}" in subset.split(",") and words[words.index(module) - 1] == "-skip"
        assert ("-no-feature-wayland-server" in words) is (variant.platform.host is Host.LINUX)


def test_the_opc_ua_plugin_does_not_link_openssl() -> None:
    for variant in recipe.variants():
        assert any("-no-feature-open62541-security" in c.words for c in recipe.qt_commands(variant))


def test_linux_x64_is_built_for_every_processor() -> None:
    """The baseline, not the default of the compiler; after ``--``, the arguments of CMake."""
    for variant in recipe.variants():
        assert variant.platform is not None
        x64 = variant.platform.host is Host.LINUX and variant.platform.architecture is Architecture.X64
        (configure,) = (c.words for c in recipe.qt_commands(variant) if "-prefix" in c.words)
        flags = tuple(w for w in configure if "-march=" in w)
        assert flags == (("-DCMAKE_C_FLAGS=-march=x86-64", "-DCMAKE_CXX_FLAGS=-march=x86-64") if x64 else ())
        assert all(configure.index("--") < configure.index(flag) for flag in flags)
