# Optional developer tools

Run `make install` in a terminal to see a grouped checklist. All tools start selected. Enter one or more numbers to toggle individual tools, then press Enter to confirm. Enter `n` to skip the checklist. The installer checks the selected commands first and downloads only missing tools. Existing installations stay in place.

```sh
make install DEV_TOOLS=yes   # Select all tools without prompting
make install DEV_TOOLS=no    # Install Prompt Base only
```

With no terminal, the optional stage is skipped unless you pass `DEV_TOOLS=yes`. Domain packs are selected separately through `PACKS`.

## What each tool helps with

| Group | Tool | Why install it |
| --- | --- | --- |
| Python environments | [uv](https://docs.astral.sh/uv/) | Run Python tools in isolated environments and resolve dependencies quickly. |
| Search and navigation | [ripgrep](https://github.com/BurntSushi/ripgrep) | Use `rg` for fast text and regular expression searches that respect ignore files. |
| Search and navigation | [fd](https://github.com/sharkdp/fd) | Locate files and directories by name. The installer also detects Ubuntu and Debian's `fdfind` command. |
| Search and navigation | [jq](https://jqlang.org/) | Pull the fields you need from JSON output, which reduces what an agent needs to read. |
| Search and navigation | [ast-grep](https://ast-grep.github.io/) | Search for programming constructs by syntax, such as calls or definitions with a particular shape. |
| Agent context | [RTK](https://github.com/rtk-ai/rtk) | Condense common terminal output so the agent consumes fewer tokens. |
| Agent context | [Headroom](https://github.com/headroomlabs-ai/headroom) | Compress or retrieve chunks of tool output through a local MCP server. |
| Agent context | [Graphify](https://github.com/Graphify-Labs/graphify) | Build a local graph of code relationships for dependency and call-path questions. |
| Security checks | [Gitleaks](https://github.com/gitleaks/gitleaks) | Find potential credentials in files or Git history before sharing changes. |
| Security checks | [Trivy](https://trivy.dev/) | Check dependency manifests and container images against vulnerability databases. |
| Security checks | [Semgrep](https://semgrep.dev/) | Check source for patterns identified by reviewed rules, including common security mistakes. |
| Commit checks | [pre-commit](https://pre-commit.com/) | Run a project's configured checks consistently before committing. |

## Compatibility and installation paths

- Optional installation supports Linux and macOS on x86-64 and ARM64. The Python tools use wheels in isolated environments. Install a compatible Python from 3.11.5 through 3.14 for these tools. The installer uses `uv` when available or Python's `venv` and `pip`. On some Linux distributions, `venv` is packaged separately. Wheel availability still depends on the tool, OS version, and architecture.
- Native binaries come from pinned GitHub Releases and are verified against the SHA-256 digests in [the release catalog](../scripts/dev_tools.json). Python tools use pinned versions from PyPI. Source builds, system-wide installation, and automatic dependency upgrades are outside this installation step.
- Launchers live in `~/.agents/prompt_base/dev-tools/bin/`. When a corresponding path is free, the installer links it from `~/.local/bin/`. To apply the settings below when you already have a tool elsewhere on your PATH, invoke the Prompt Base launcher directly.
- The installer adds RTK hooks for compatible versions of Codex CLI, Claude Code, and Antigravity. Headroom uses local stdio MCP so each assistant can launch it on demand. Codex must be available on PATH to register it automatically. Existing hooks and MCP entries are kept. A fresh assistant session can pick up the new configuration. Confined installations such as Snap may restrict executing tools from your home directory.
- The `local-code-tools` skill helps agents pick and run the installed checks. Git hooks are managed by each repository's pre-commit configuration. Use `pre-commit install` in a repository when you want its hook enabled.

## Privacy and network access

| Tool | Prompt Base launcher settings and network behavior |
| --- | --- |
| RTK | Disables remote telemetry. RTK can still keep local token and recall data. |
| Headroom | Disables the upload beacon, telemetry, usage reporting, metric exports, and version checks. The MCP process runs in offline mode. An independently running Headroom proxy or existing MCP entry has its own settings. |
| Graphify | Defaults to local graph extraction with the remote semantic backend disabled. Disables the optional local query log. Use `--code-only` for a graph limited to source code. |
| Trivy | Disables telemetry, version checks, and remote package metadata lookups. Downloading vulnerability databases and container images can still contact registries. |
| Semgrep | Disables metrics and version checks. Use a local rules file with `semgrep scan` for an offline source check. Fetching registry rules or signing into the hosted platform uses the network. |
| Gitleaks | Local scans can redact matches with `--redact=100`, as shown in the skill. |
| pre-commit | May fetch hook repositories and language dependencies the first time a hook runs. The checks executed depend on the repository's hook configuration. |
| rg, fd, jq, ast-grep | The local search and parsing commands operate on the files supplied to them. |
| uv | May contact package indexes to resolve or download packages for commands you run. |

Telemetry settings apply to these launchers. The coding assistants and model providers have separate privacy settings.
