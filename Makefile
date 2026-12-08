# Prompt Base - Global Mode
# Supported: Antigravity 2.x, Claude Code, Codex CLI

# Audit project structure
audit:
	@python3 scripts/checklist.py .

# Run integration tests
test:
	@python3 scripts/test_integration.py
	@python3 scripts/test_golden_eval.py
	@python3 -m unittest discover -s tests/skills -p "test_*.py"
	@python3 -m unittest discover -s tools/tests -p "test_*.py"
	@python3 -m unittest discover -s tests/install -p "test_*.py"

# Fast gate used by the Stop hook (R11): structure audit & memory freshness (< 2s, low RAM)
verify-fast: audit memory-stale

# Full gate used for pre-commit / final checks: structure audit, tests, skill gates, memory freshness
verify: audit test skill-check memory-stale

# Regenerate registry.min.json from all SKILL.md files
registry:
	@python3 scripts/skill_lint.py --pre-gen
	@python3 scripts/generate_registry.py
	@python3 scripts/skill_lint.py

# Scaffold a new skill: make new-skill NAME=my-skill DESCRIPTION="..."
new-skill:
	@python3 scripts/create_skill.py "$(NAME)" --description "$(DESCRIPTION)"

# Run skill gates
skill-check:
	@if [ -z "$(SKILL)" ]; then \
		echo "Running Tier 1 (Lint) for all skills..." && \
		python3 scripts/skill_lint.py && \
		echo "Running Tier 2 (Trigger Test)..." && \
		python3 scripts/trigger_test.py && \
		echo "Running Tier 0 (Contract)..." && \
		python3 scripts/skill_contract.py; \
	else \
		echo "Running Tier 1 (Lint) for $(SKILL)..." && \
		python3 scripts/skill_lint.py && \
		echo "Running Tier 2 (Trigger Test)..." && \
		python3 scripts/trigger_test.py && \
		echo "Running Tier 0 (Contract)..." && \
		python3 scripts/skill_contract.py && \
		echo "Please run make skill-eval SKILL=$(SKILL) if eval: required."; \
	fi

skill-eval:
	@if [ -z "$(SKILL)" ]; then echo "SKILL required"; exit 1; fi
	@if [ -n "$(PROMPT)" ]; then \
		python3 scripts/golden_eval.py $(SKILL) --prompt "$(PROMPT)"; \
	else \
		python3 scripts/golden_eval.py $(SKILL); \
	fi

# Skill usage x cost x freshness report from local agent logs (read-only; docs/reports is gitignored)
skill-usage:
	@python3 scripts/skill_usage.py --days $(or $(DAYS),90) --out docs/reports/skill-usage-$$(date +%F).md

# Move an unused skill out of registry and installs, or bring it back (then refresh it with /build-skill)
skill-archive:
	@if [ -z "$(SKILL)" ]; then echo "SKILL required"; exit 1; fi
	@python3 scripts/skill_archive.py archive "$(SKILL)" $(if $(DROP_AGENT_REFS),--drop-agent-refs,)

skill-restore:
	@if [ -z "$(SKILL)" ]; then echo "SKILL required"; exit 1; fi
	@python3 scripts/skill_archive.py restore "$(SKILL)"

# Same for agents; also updates the Agents table in AGENTS.md when it has one
agent-archive:
	@if [ -z "$(AGENT)" ]; then echo "AGENT required"; exit 1; fi
	@python3 scripts/skill_archive.py archive --agent "$(AGENT)"

agent-restore:
	@if [ -z "$(AGENT)" ]; then echo "AGENT required"; exit 1; fi
	@python3 scripts/skill_archive.py restore --agent "$(AGENT)"

# Which skills have golden tasks (add STRICT=1 to fail when any is missing)
eval-coverage:
	@python3 scripts/golden_eval.py --coverage $(if $(STRICT),--strict,)

eval-all:
	@echo "Running evaluation for all skills in evals/golden/..."
	@for skill_dir in evals/golden/*/; do \
		skill_name=$$(basename "$$skill_dir"); \
		if [ "$$skill_name" != "fixtures" ]; then \
			echo "======================================"; \
			echo "Evaluating $$skill_name"; \
			echo "======================================"; \
			python3 scripts/golden_eval.py "$$skill_name" || exit 1; \
		fi \
	done

# Install/Update shared runtime locally to ~/.agents
# Canonical home for shared tools, trust list, memory store and the install record.
PACKS ?=
PACKS_ARG := '$(subst ','"'"',$(PACKS))'
PACKS_FLAG := $(if $(strip $(PACKS)),--packs $(PACKS_ARG),)

install-agents:
	@python3 scripts/install.py --check-packs $(PACKS_ARG)
	@echo "Installing shared runtime to ~/.agents..."
	@mkdir -p ~/.agents/tools ~/.agents/prompt_base_memory
	@cp -f tools/*.py ~/.agents/tools/
	@echo "Shared ~/.agents runtime complete."

# Each install renders AGENTS.md into the tool's rules file (inside prompt-base markers) and
# copies core skills (plus optional domain packs via PACKS=web,backend,mobile,specialty or PACKS=all;
# omitting PACKS preserves the selection recorded in ~/.agents/prompt_base/installed.json).
# Only paths recorded in ~/.agents/prompt_base/installed.json are replaced or removed; the user's
# own skills, agents and rules are left alone (scripts/install.py).
# Optional personal layer: ~/.agents/personal.md (template: docs/personal-template.md).

# Antigravity: rules ~/.gemini/GEMINI.md, skills ~/.gemini/config/skills.
# Hooks are merged into ~/.gemini/config/hooks.json without dropping the user's own entries.
install-gemini: install-agents
	@python3 scripts/install.py gemini $(PACKS_FLAG)
	@python3 scripts/install_gemini_hooks.py --source hooks.gemini.json --dest ~/.gemini/config/hooks.json

# Claude Code: rules ~/.claude/CLAUDE.md, skills ~/.claude/skills, agents ~/.claude/agents.
# Hook entries are merged into the user's ~/.claude/settings.json, never replacing it.
install-claude: install-agents
	@python3 scripts/install.py claude $(PACKS_FLAG)
	@python3 scripts/install_settings.py --source settings.json --dest ~/.claude/settings.json

# Codex CLI: rules ~/.codex/AGENTS.md, skills ~/.agents/skills (run with $name or /skills).
install-codex: install-agents
	@python3 scripts/install.py codex $(PACKS_FLAG)

# Install for all supported assistants in order because they share one ownership record.
DEV_TOOLS ?= ask
DEV_TOOLS_ARG := '$(subst ','"'"',$(DEV_TOOLS))'

install:
	@$(MAKE) -j1 install-gemini install-claude install-codex
	@python3 scripts/install_dev_tools.py $(DEV_TOOLS_ARG)

# --- Context memory engine (opt-in) ---

# Build isolated venvs for the memory engine's heavy deps (fastembed/onnxruntime,
# sqlite-vec) - never installed into the user's global Python - then calibrate the
# recall latency budget against this checkout. A real project's own calibration
# normally happens automatically on that project's first PreCompact run instead;
# this is for setup/dev use. Idempotent: safe to re-run.
memory-setup:
	@[ -d ~/.agents/venv ] || python3 -m venv ~/.agents/venv
	@~/.agents/venv/bin/pip install --quiet --upgrade pip
	@~/.agents/venv/bin/pip install --quiet -r requirements.txt
	@$(MAKE) memory-bench
	@echo "memory-setup complete."

# Agent-neutral Python runner: prefers ~/.agents/venv, then legacy venvs, fallback to python3
PY_VENV := $(shell if [ -x ~/.agents/venv/bin/python ]; then echo ~/.agents/venv/bin/python; elif [ -x ~/.gemini/venv/bin/python ]; then echo ~/.gemini/venv/bin/python; elif [ -x ~/.claude/venv/bin/python ]; then echo ~/.claude/venv/bin/python; elif [ -x ~/.codex/venv/bin/python ]; then echo ~/.codex/venv/bin/python; else echo python3; fi)

# Force a fresh cold-start latency measurement for the current project.
memory-bench:
	@$(PY_VENV) tools/memory_bench.py --root .

# Create an empty, schema-correct .ai-memory/memory.db for the current project.
memory-init:
	@python3 tools/memory_init.py --root .

# Read-only report: docs/ai state, this agent's derived index, leftover index dirs.
memory-status:
	@$(PY_VENV) tools/memory_status.py --root .

# Is docs/ai project memory stale? (exit 1 when an autoRefreshTriggers file changed)
memory-stale:
	@python3 tools/memory_stale.py --root .

# Rebuild the derived index from docs/ai/adr/ + docs/ai/archive/ markdown.
memory-rebuild:
	@$(PY_VENV) tools/memory_rebuild.py --root .

# Trust current project for automated hooks (verify gate, memory recall/invariants)
trust:
	@python3 tools/pb_trust.py --add .
	@echo "Project trusted for automated hooks."

# Remove current project from trust list
untrust:
	@python3 tools/pb_trust.py --remove .
	@echo "Project removed from trust list."

clone-references: ## Clone external test/skill references
	@echo "==> Cloning external references..."
	bash scripts/clone_references.sh

test-explore-codebase:
	@$(MAKE) skill-eval SKILL=explore-codebase
