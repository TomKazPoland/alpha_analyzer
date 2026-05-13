# AGENTS.md — Alpha Analyzer

Operating rules for AI agents and developers working on Alpha Analyzer.

## Core methodology

```text
DIAG -> ROOT CAUSE -> PATCH -> VERIFY -> STAT
```

No guessing. If confidence is below 90%, stop and request exact diagnostics.

## Source of truth

Source of truth is current code, diagnostics and runtime state. Not memory, old assumptions, previous summaries, or GitHub alone.

## Runtime truth

Production Python:

```text
/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python
```

Passenger config:

```text
/home/potrzebuje/public_html/apps/alpha-analyzer/.htaccess
```

Restart:

```bash
touch /home/potrzebuje/Projects/alpha_analyzer/tmp/restart.txt
```

## Script rules

Scripts must start with `cat > /home/potrzebuje/tmp/<script_name>.sh <<'EOF'`, use absolute paths, log to project logs, backup to archive, avoid secrets, use quoted heredocs, respect cPanel output limits, and include rollback commands for patches.

## Patch rules

Patch one concern at a time.

For UI:

```text
PATCH_OK != UI_OK
```

Required chain:

```text
PATCH_OK -> file grep OK -> live HTML OK -> browser visible OK -> console no errors
```

## API contract rule

The chart API key must remain:

```text
technical_indicators
```

Any API contract change requires synchronized backend, frontend and documentation updates.

## Git rules

Never commit runtime files, DB files, logs, archives, secrets, or tokens.

Use branches:
- `feature/ui-polish`
- `feature/benchmark-comparison`
- `feature/portfolio-composition`
- `feature/llm-orchestration`

Git should preserve the code and documentation history needed to reconstruct the program development process.

## Documentation rules

Documentation must be in English.

Required:
- README.md
- RUNBOOK.md
- AGENTS.md
- CHANGELOG.md
- docs/DECISIONS.md
- docs/ARCHITECTURE.md
- docs/OPERATIONS_HISTORY.md
- SECURITY.md
- docs/RESTORE.md

## Investment boundary

The app provides informational interpretation only.

Required wording:

```text
Informational interpretation, not an investment recommendation.
```
