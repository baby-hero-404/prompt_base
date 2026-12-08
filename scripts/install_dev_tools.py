#!/usr/bin/env python3
"""Select and install optional developer tools for the current user."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path, PurePosixPath
from urllib.request import urlopen

from dev_tool_integrations import configure_agents, write_file

CATALOG = Path(__file__).with_name("dev_tools.json")
INSTALL_DIR = Path(".agents/prompt_base/dev-tools")
PYPI = "https://pypi.org/simple"
LAUNCHER_MARKER = "# Prompt Base developer tool"
PRIVACY = {
    "rtk": {"RTK_TELEMETRY_DISABLED": "1"},
    "headroom": {
        "HEADROOM_BEACON": "off",
        "HEADROOM_TELEMETRY": "off",
        "HEADROOM_USAGE_REPORTING": "0",
        "HEADROOM_UPDATE_CHECK": "off",
        "HEADROOM_OTEL_METRICS_ENABLED": "false",
        "DO_NOT_TRACK": "1",
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "MEM0_TELEMETRY": "False",
        "OTEL_SDK_DISABLED": "true",
    },
    "graphify": {"GRAPHIFY_BACKEND": "none", "GRAPHIFY_QUERY_LOG_DISABLE": "1"},
    "trivy": {
        "TRIVY_DISABLE_TELEMETRY": "true",
        "TRIVY_SKIP_VERSION_CHECK": "true",
        "TRIVY_OFFLINE_SCAN": "true",
    },
    "semgrep": {
        "SEMGREP_SEND_METRICS": "off",
        "SEMGREP_ENABLE_VERSION_CHECK": "0",
        "OTEL_SDK_DISABLED": "true",
    },
}


def select_tools(
    groups: list, mode: str, *, interactive: bool, available: set[str] | None = None,
) -> list[str]:
    names = [name for _, _, tools in groups for name in tools]
    if mode == "yes":
        return names
    if mode == "no" or not interactive:
        return []
    selected = set(range(1, len(names) + 1))
    while True:
        number = 0
        print("\nOptional developer tools")
        for title, purpose, tools in groups:
            print(f"  {title} — {purpose}")
            for name in tools:
                number += 1
                mark = "x" if number in selected else " "
                status = " (already available)" if available and name in available else ""
                print(f"    [{mark}] {number:2}. {name}{status}")
        try:
            answer = input("Numbers to toggle (space or comma separated), Enter to install, n to skip: ").strip().lower()
        except EOFError:
            return []
        if answer in {"", "y", "yes"}:
            return [name for number, name in enumerate(names, 1) if number in selected]
        if answer in {"n", "no", "q"}:
            return []
        try:
            toggles = {int(item) for item in answer.replace(",", " ").split()}
        except ValueError:
            toggles = set()
        if toggles and all(1 <= number <= len(names) for number in toggles):
            selected.symmetric_difference_update(toggles)
        else:
            print(f"Enter tool numbers from 1 to {len(names)}.")


def platform_key(system: str, architecture: str) -> str | None:
    architecture = {"amd64": "x86_64", "arm64": "aarch64"}.get(architecture.lower(), architecture.lower())
    if system in {"Linux", "Darwin"} and architecture in {"x86_64", "aarch64"}:
        return f"{system.lower()}-{architecture}"
    return None


def archive_binary(data: io.BytesIO, name: str) -> bytes:
    with tarfile.open(fileobj=data, mode="r:gz") as archive:
        binaries = []
        for member in archive:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"unsafe archive entry: {member.name}")
            if path.name == name and member.isfile():
                binaries.append(member)
        if len(binaries) != 1 or not 0 < binaries[0].size <= 256 * 1024 * 1024:
            raise ValueError(f"release must contain one executable named {name}")
        with archive.extractfile(binaries[0]) as binary:
            return binary.read()


def install_release(name: str, release: dict, directory: Path, system: str | None) -> Path:
    asset = release["assets"].get(system)
    if asset is None:
        raise ValueError("no published binary for this operating system and architecture")
    filename, expected = asset
    url = f"https://github.com/{release['repo']}/releases/download/{release['tag']}/{filename}"
    with urlopen(url, timeout=40) as response:
        data = response.read(80 * 1024 * 1024 + 1)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {filename}")
    if filename.endswith(".tar.gz"):
        data = archive_binary(io.BytesIO(data), name)
    path = directory / "native" / f"{name}-{release['tag']}" / name
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"existing binary differs from the verified release: {path}")
    write_file(path, data, mode=0o755)
    return path


def find_tool(name: str, home: Path) -> Path | None:
    alternate = shutil.which("fdfind") if name == "fd" else None
    for candidate in (shutil.which(name), home / ".local/bin" / name, alternate):
        if candidate:
            path = Path(candidate).absolute()
            if path.is_file() and os.access(path, os.X_OK):
                return path
    return None


def install_package(name: str, package: str, directory: Path, home: Path) -> Path:
    uv = find_tool("uv", home)
    if uv:
        launchers = directory / "uv-bin"
        env = {key: value for key, value in os.environ.items() if not key.startswith("UV_")}
        env.update(UV_TOOL_DIR=str(directory / "uv-tools"), UV_TOOL_BIN_DIR=str(launchers))
        subprocess.run([
            str(uv), "tool", "install", "--no-config", "--no-build", "--no-python-downloads",
            "--python", ">=3.11.5,<3.15", "--default-index", PYPI, package,
        ], check=True, env=env, cwd=home)
        return launchers / name
    if not (3, 11, 5) <= sys.version_info < (3, 15):
        raise ValueError("install Python 3.11.5–3.14 with venv support or use uv with an existing compatible Python")
    environment = directory / "venvs" / name
    subprocess.run([sys.executable, "-I", "-m", "venv", str(environment)], check=True, cwd=home)
    env = {key: value for key, value in os.environ.items() if not key.startswith("PIP_")}
    env["PIP_CONFIG_FILE"] = os.devnull
    subprocess.run([
        str(environment / "bin/python"), "-I", "-m", "pip", "install",
        "--disable-pip-version-check", "--only-binary=:all:", "--index-url", PYPI, package,
    ], check=True, env=env, cwd=home)
    return environment / "bin" / name


def install_missing(name: str, catalog: dict, directory: Path, home: Path) -> Path:
    if name in catalog["packages"]:
        return install_package(name, catalog["packages"][name], directory, home)
    system = platform_key(platform.system(), platform.machine())
    return install_release(name, catalog["releases"][name], directory, system)


def ensure_tool(name: str, catalog: dict, home: Path) -> Path:
    directory = home / INSTALL_DIR
    launcher = directory / "bin" / name
    existing = find_tool(name, home)
    if existing and existing.resolve() == launcher:
        lines = launcher.read_text(encoding="utf-8").splitlines()
        if launcher.is_symlink() or LAUNCHER_MARKER not in lines[:2] or not lines[-1].startswith("exec "):
            raise ValueError(f"managed launcher conflicts with {launcher}")
        existing = Path(shlex.split(lines[-1])[1])
        if not existing.is_file() or not os.access(existing, os.X_OK):
            existing = None
    executable = existing or install_missing(name, catalog, directory, home)
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise ValueError(f"entry point missing after installation: {executable}")
    lines = ["#!/bin/sh", LAUNCHER_MARKER]
    lines.extend(f"export {key}={shlex.quote(value)}" for key, value in PRIVACY.get(name, {}).items())
    if name == "headroom":
        lines.extend([
            'if [ "${1-}" = mcp ] && [ "${2-}" = serve ]; then',
            "    export HEADROOM_OFFLINE=1 HF_HUB_OFFLINE=1",
            "fi",
        ])
    lines.extend([f'exec {shlex.quote(str(executable))} "$@"', ""])
    if launcher.is_symlink() or (launcher.exists() and LAUNCHER_MARKER not in launcher.read_text(encoding="utf-8").splitlines()[:2]):
        raise ValueError(f"managed launcher conflicts with {launcher}")
    write_file(launcher, "\n".join(lines).encode(), mode=0o755)
    alias = home / ".local/bin" / name
    if not alias.exists() and not alias.is_symlink():
        alias.parent.mkdir(parents=True, exist_ok=True)
        try:
            alias.symlink_to(launcher)
        except FileExistsError:
            pass
    source = "found" if existing else "installed"
    print(f"  {name}: {source} at {executable}")
    return launcher


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("ask", "yes", "no"), default="ask")
    args = parser.parse_args()
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    home = Path.home().resolve()
    interactive = sys.stdin.isatty()
    available = {
        name for _, _, tools in catalog["groups"] for name in tools if find_tool(name, home)
    } if interactive and args.mode == "ask" else set()
    selected = select_tools(catalog["groups"], args.mode, interactive=interactive, available=available)
    if not selected:
        print("Optional developer tools skipped.")
        return 0
    if platform_key(platform.system(), platform.machine()) is None:
        print("Optional developer tool installation supports Linux and macOS on x86-64 and ARM64.", file=sys.stderr)
        return 1
    launchers = {}
    failed = False
    for name in selected:
        try:
            launchers[name] = ensure_tool(name, catalog, home)
        except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
            failed = True
            print(f"  {name}: {error}", file=sys.stderr)
    failed = not configure_agents(launchers, home) or failed
    print(f"Developer tool launchers: {home / INSTALL_DIR / 'bin'}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
