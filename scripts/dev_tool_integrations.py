"""Register optional developer tools without replacing existing agent entries."""
from __future__ import annotations

import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from functools import partial
from pathlib import Path

SKILL = Path(__file__).with_name("local_code_tools.md")


def write_file(path: Path, content: bytes, *, mode: int) -> None:
    if path.is_symlink():
        raise ValueError(f"refusing to replace symlink: {path}")
    if path.is_file() and stat.S_IMODE(path.stat().st_mode) == mode and path.read_bytes() == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        staging = Path(stream.name)
        try:
            stream.write(content)
            stream.flush()
            os.fchmod(stream.fileno(), mode)
            os.replace(staging, path)
        finally:
            staging.unlink(missing_ok=True)


def read_config(path: Path) -> dict:
    if path.is_symlink():
        raise ValueError(f"refusing to modify symlink: {path}")
    if not path.exists():
        return {}
    existing = json.loads(path.read_text(encoding="utf-8").strip() or "{}")
    if not isinstance(existing, dict):
        raise TypeError(f"expected a JSON object in {path}")
    return existing


def write_config(path: Path, config: dict) -> None:
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    write_file(path, (json.dumps(config, indent=2) + "\n").encode(), mode=mode)


def register_mcp(path: Path, launcher: Path, *, claude: bool = False) -> None:
    config = read_config(path)
    servers = config.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise TypeError(f"expected an MCP server map in {path}")
    if "headroom" not in servers:
        server = {"command": str(launcher), "args": ["mcp", "serve"]}
        if claude:
            server["type"] = "stdio"
        servers["headroom"] = server
        write_config(path, config)


def verify_headroom(launcher: Path, home: Path) -> None:
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "prompt-base", "version": "1"},
        },
    }
    response = subprocess.run(
        [str(launcher), "mcp", "serve"], cwd=home, timeout=15, check=False,
        input=json.dumps(request) + "\n", stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    )
    if response.returncode == 0:
        for line in response.stdout.splitlines():
            message = json.loads(line)
            if message.get("id") == request["id"] and "serverInfo" in message.get("result", {}):
                return
    raise ValueError("Headroom MCP did not initialize. Check that the installed CLI supports MCP.")


def register_codex_mcp(codex: str, launcher: Path, home: Path) -> None:
    check = subprocess.run(
        [codex, "mcp", "list", "--json"], cwd=home, timeout=15, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    )
    servers = json.loads(check.stdout)
    if not isinstance(servers, list) or any(not isinstance(server, dict) for server in servers):
        raise ValueError("unexpected output from codex mcp list --json")
    if not any(server.get("name") == "headroom" for server in servers):
        subprocess.run(
            [codex, "mcp", "add", "headroom", "--", str(launcher), "mcp", "serve"],
            cwd=home, timeout=15, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )


def register_rtk(path: Path, launcher: Path, agent: str) -> None:
    check = subprocess.run(
        [str(launcher), "hook", agent, "--help"], timeout=10, check=False,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if check.returncode != 0:
        raise ValueError(f"installed RTK lacks the {agent} hook. Check its version.")
    config = read_config(path)
    if agent == "antigravity":
        if "rtk" in config:
            return
        parent = config.setdefault("rtk", {})
    else:
        parent = config.setdefault("hooks", {})
    if not isinstance(parent, dict):
        raise TypeError(f"expected a hook map in {path}")
    events = parent.setdefault("PreToolUse", [])
    if not isinstance(events, list):
        raise TypeError(f"expected a PreToolUse hook list in {path}")
    for event in events:
        if not isinstance(event, dict):
            continue
        hooks = event.get("hooks", [])
        if isinstance(hooks, list) and any(
            "rtk" in str(hook.get("command", "")).lower() for hook in hooks if isinstance(hook, dict)
        ):
            return
    events.append({
        "matcher": "run_command" if agent == "antigravity" else "Bash",
        "hooks": [{"type": "command", "command": f"{shlex.quote(str(launcher))} hook {agent}"}],
    })
    write_config(path, config)


def register_skill(path: Path) -> None:
    if not path.exists() and not path.is_symlink():
        write_file(path, SKILL.read_bytes(), mode=0o644)


def configure_agents(launchers: dict[str, Path], home: Path) -> bool:
    config = home / ".gemini/config"
    actions = []
    success = True
    headroom = launchers.get("headroom")
    if headroom:
        try:
            verify_headroom(headroom, home)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            success = False
            headroom = None
            print(f"  Headroom MCP: {error}", file=sys.stderr)
    if headroom:
        actions.extend([
            ("Claude Code MCP", partial(register_mcp, home / ".claude.json", headroom, claude=True)),
            ("Antigravity MCP", partial(register_mcp, config / "mcp_config.json", headroom)),
        ])
        legacy = home / ".gemini/antigravity/mcp_config.json"
        if legacy.is_file():
            actions.append(("Antigravity IDE MCP", partial(register_mcp, legacy, headroom)))
        codex = shutil.which("codex")
        if codex:
            actions.append(("Codex MCP", partial(register_codex_mcp, codex, headroom, home)))
        else:
            print(f"  Codex MCP: add with codex mcp add headroom -- {shlex.quote(str(headroom))} mcp serve after installing Codex.")
    if "rtk" in launchers:
        for agent, path in (
            ("codex", home / ".codex/hooks.json"),
            ("claude", home / ".claude/settings.json"),
            ("antigravity", config / "hooks.json"),
        ):
            actions.append((f"{agent} RTK hook", partial(register_rtk, path, launchers["rtk"], agent)))
    if launchers.keys() & {"graphify", "gitleaks", "trivy", "semgrep", "pre-commit"}:
        for folder in (home / ".agents/skills", home / ".claude/skills", config / "skills"):
            actions.append(("Local code tools skill", partial(register_skill, folder / "local-code-tools/SKILL.md")))
    for label, action in actions:
        try:
            action()
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
            success = False
            print(f"  {label}: {error}", file=sys.stderr)
    return success
