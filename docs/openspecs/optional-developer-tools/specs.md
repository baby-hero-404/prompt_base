# Installer behavior

- A successful interactive `make install` shows one grouped checklist. Each tool is selected by default. The user can toggle individual tools and confirm with Enter or cancel the entire selection. A run without a terminal skips the optional stage unless `DEV_TOOLS=yes` is passed. `DEV_TOOLS=no` skips it explicitly.
- Detect existing commands before installing. Keep user installations and configuration entries. Use isolated Python environments and pinned upstream release assets verified by SHA-256.
- Support the published Linux and macOS assets for x86-64 and ARM64. Report unavailable platforms, missing prerequisites, and failures without abandoning later groups.
- Apply privacy defaults when launching tools through Prompt Base. Set up RTK hooks and local Headroom MCP on compatible assistant installations. Make Graphify and the check commands discoverable through the same local skill.
- Explain every tool's purpose, prerequisites, download behavior, telemetry defaults, and how to skip groups in the repository documentation.
