---
name: local-code-tools
description: Use when tracing code relationships with Graphify or running local secret, dependency, and source checks with Gitleaks, Trivy, Semgrep, or pre-commit.
---

# Local code tools

Use the executable under `~/.agents/prompt_base/dev-tools/bin/` for each tool installed through the Prompt Base checklist. Those launchers apply the tool's privacy settings. Check that the chosen CLI exists before calling it.

- **Graphify**. From the repository root, run `graphify extract src --code-only --out .` with a scoped source directory. Use `graphify query "question"` or `graphify path "source" "target"` to inspect the resulting local graph. Keep graph artifacts out of commits.
- **Gitleaks**. Use `gitleaks git --redact=100 .` to scan Git history. Report locations and rule IDs with the matched values redacted.
- **Trivy**. Use `trivy fs --scanners vuln .` for dependencies or `trivy image --scanners vuln IMAGE` for a container. Database and image downloads may use the network.
- **Semgrep**. Use `semgrep scan --metrics=off --disable-version-check --config RULES.yml PATH` with a reviewed local rule file.
- **pre-commit**. Use the project's configuration. Review whether any hook rewrites files before running `pre-commit run --all-files`.
- **Headroom**. Use the local Headroom MCP server to compress long tool output when useful.
