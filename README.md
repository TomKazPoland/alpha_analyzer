# Alpha Analyzer

Production Flask application for financial instrument and investment fund analysis.

Last documentation refresh: 2026-05-13 08:40 UTC

Production URL: https://potrzebuje.pl/apps/alpha-analyzer

Main instrument: `2709.n` = Goldman Sachs SFIO Globalny Spółek Dywidendowych

## Current baseline

Stable local commit before this documentation refresh:

```text
edbfeff
Stabilize Alpha Analyzer technical indicators and LLM analysis UI
```

The application is no longer in bootstrap stage.

Implemented scope:
- Flask application deployed under Passenger / LiteSpeed / cPanel.
- SQLite persistence.
- Local CSV import workflow.
- Chart API.
- Price and trend chart.
- Technical indicators.
- Canvas overlays.
- Market state summary.
- OpenAI GPT-4.1 assisted analysis UI.
- Official-source context extraction for LLM prompts.
- Mobile and tablet layouts visually checked during Alp9.

## Runtime

Production Python:

```text
/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python
```

Project root:

```text
/home/potrzebuje/Projects/alpha_analyzer
```

Passenger config:

```text
/home/potrzebuje/public_html/apps/alpha-analyzer/.htaccess
```

Expected Passenger config:

```text
PassengerAppRoot "/home/potrzebuje/Projects/alpha_analyzer"
PassengerBaseURI "/apps/alpha-analyzer"
PassengerPython "/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python"
PassengerStartupFile wsgi.py
```

## Core paths

```text
Database: /home/potrzebuje/Projects/alpha_analyzer/data/alpha_analyzer.db
Logs: /home/potrzebuje/Projects/alpha_analyzer/logs
Archive: /home/potrzebuje/Projects/alpha_analyzer/archive
CSV source: /home/potrzebuje/ftphost/2709_n_d.csv
Secrets: /home/potrzebuje/Projects/Secrets/chatgpt.php
Admin token: /home/potrzebuje/Projects/alpha_analyzer/data/admin_update_token.txt
```

Runtime files, secrets, logs, archives, tokens and database files must not be committed.

## Main source files

- `app/main.py`
- `templates/instrument.html`
- `static/js/chart.js`
- `app/llm/openai_client.py`
- `app/llm/prompt_builder.py`
- `app/llm/source_fetcher.py`

## Chart API contract

The chart API must return:

```text
dates
close
trend
period
technical_indicators
```

Current `technical_indicators` fields:

```text
trend_deviation_percent
rsi14
volatility_percent
max_drawdown_percent
distance_from_ath_percent
momentum_20d_percent
```

These values drive the technical indicators table, holder meaning column, momentum badge, market state summary and market heat classification.

## Current UI features

- chart canvas
- blue price line
- red trend line
- ATH horizontal line
- drawdown zone
- trend channel
- market state summary
- Trend / Momentum / Risk / Market heat values
- technical indicators table
- fund holder meaning column
- momentum badge
- LLM advanced analysis panel

Market heat states: `NORMAL`, `OVERBOUGHT`, `OVERSOLD`.

## LLM and source context

The app includes OpenAI GPT-4.1 assisted analysis. OpenAI settings are loaded from:

```text
/home/potrzebuje/Projects/Secrets/chatgpt.php
```

This file must never be committed.

## Admin token and import security

The admin import endpoint uses a runtime token stored outside Git:

```text
/home/potrzebuje/Projects/alpha_analyzer/data/admin_update_token.txt
```

Endpoint pattern:

```text
/admin/update-data-local/<symbol>?token=<token>
```

The token must never be committed, printed in logs, or exposed in examples.

## Backup and reproducibility strategy

Git/GitHub should contain source code, documentation, runbook, agent rules, architecture decisions, version history, branch history, changelog and decision records.

Server runtime should contain SQLite database, secrets, admin token, logs, archive snapshots and generated backups.

Current Alp9 safety snapshot:

```text
/home/potrzebuje/Projects/alpha_analyzer/archive/alp9_safety_snapshot_20260512_180328.tar.gz
```

Recommended branches:
- `feature/ui-polish`
- `feature/benchmark-comparison`
- `feature/portfolio-composition`
- `feature/llm-orchestration`

## UX status

Mobile: acceptable. Tablet: good.

Known UX limitations:
- indicators table is dense on mobile;
- holder meaning text is long on small screens;
- LLM section needs visual polish;
- chart has no tooltip, zoom, pan, or touch inspection.

## Investment interpretation boundary

Alpha Analyzer provides informational technical interpretation. It must not be treated as investment advice.

Required wording:

```text
Informational interpretation, not an investment recommendation.
```

## Known operational traps

```text
PATCH_OK != UI_OK
```

Required UI verification chain:

```text
PATCH_OK -> file grep OK -> live HTML OK -> browser visible OK -> console no errors
```

## Roadmap

Near-term:
1. Documentation commit.
2. Optional GitHub push.
3. UI polish.
4. Benchmark comparison architecture.
5. Portfolio composition/source layer.

Mid-term:
1. Parent fund comparison.
2. Benchmark-relative returns.
3. Rolling volatility.
4. Drawdown recovery time.
5. CAGR.
6. Portfolio holdings, sector and country exposure.
7. LLM output caching.
8. Per-stage LLM orchestration.
9. Cost and rate-limit controls.


---

## Additional documentation

- `RUNBOOK.md` — operations, patching, verification and Git workflow.
- `AGENTS.md` — operating rules for AI/developer work.
- `SECURITY.md` — secrets, token and runtime-security rules.
- `CHANGELOG.md` — project change history.
- `docs/DECISIONS.md` — key project decisions.
- `docs/ARCHITECTURE.md` — runtime and component architecture.
- `docs/OPERATIONS_HISTORY.md` — operational history and lessons.
- `docs/RESTORE.md` — restore and reconstruction procedure.
