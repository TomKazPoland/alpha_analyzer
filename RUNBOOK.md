# RUNBOOK — Alpha Analyzer

Operational manual for Alpha Analyzer production work.

## Runtime model

Production runs under cPanel / LiteSpeed / Passenger.

Production Python:

```text
/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python
```

Do not use plain `python`.

Passenger config:

```text
/home/potrzebuje/public_html/apps/alpha-analyzer/.htaccess
```

## Paths

```text
Project root: /home/potrzebuje/Projects/alpha_analyzer
Public mount: /home/potrzebuje/public_html/apps/alpha-analyzer
Database: /home/potrzebuje/Projects/alpha_analyzer/data/alpha_analyzer.db
Logs: /home/potrzebuje/Projects/alpha_analyzer/logs
Archive: /home/potrzebuje/Projects/alpha_analyzer/archive
Global tmp: /home/potrzebuje/tmp
CSV source: /home/potrzebuje/ftphost/2709_n_d.csv
Secrets: /home/potrzebuje/Projects/Secrets/chatgpt.php
Admin token: /home/potrzebuje/Projects/alpha_analyzer/data/admin_update_token.txt
```

## Restart

```bash
touch /home/potrzebuje/Projects/alpha_analyzer/tmp/restart.txt
```

## Smoke tests

```bash
curl -s -I "https://potrzebuje.pl/apps/alpha-analyzer/health" | head -8
curl -s -I "https://potrzebuje.pl/apps/alpha-analyzer/instrument/2709.n" | head -8
```

Chart API contract check:

```bash
curl -s "https://potrzebuje.pl/apps/alpha-analyzer/api/instrument/2709.n/chart?period=12M" > /home/potrzebuje/tmp/alpha_chart_api.json
/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python -c '
import json
p="/home/potrzebuje/tmp/alpha_chart_api.json"
with open(p, "r", encoding="utf-8") as f:
    d=json.load(f)
print(sorted(d.keys()))
print(d.get("technical_indicators"))
'
```

Expected root keys: `close`, `dates`, `period`, `technical_indicators`, `trend`.

Expected `technical_indicators` fields:
- distance_from_ath_percent
- max_drawdown_percent
- momentum_20d_percent
- rsi14
- trend_deviation_percent
- volatility_percent

## UI verification

```text
PATCH_OK != UI_OK
```

Required chain:

```text
PATCH_OK -> file grep OK -> live HTML OK -> browser visible OK -> console no errors
```

If Market state remains on `waiting...`, verify that `static/js/chart.js` calls:

```text
renderMarketStateBox(data.technical_indicators);
```

after:

```text
renderTechnicalIndicators(data.technical_indicators);
```

## Admin token handling

Admin token file:

```text
/home/potrzebuje/Projects/alpha_analyzer/data/admin_update_token.txt
```

Do not print, commit, paste, or log the token.

## Safe script rules

Scripts should start with `cat > /home/potrzebuje/tmp/<script_name>.sh <<'EOF'`, use absolute paths, log to project logs, backup to archive, avoid secrets, use real Python runtime, use quoted heredocs, and include rollback info.

## Patch workflow

```text
DIAG -> ROOT CAUSE -> PATCH -> VERIFY -> STAT
```

## Git workflow

Current working branch during Alp9:

```text
feature/llm-feedback
```

Current stable local commit:

```text
edbfeff
Stabilize Alpha Analyzer technical indicators and LLM analysis UI
```

Never commit: `data/`, `logs/`, `tmp/`, `archive/`, `*.db`, `*.log`, `*.tar.gz`, `__pycache__/`, `*.pyc`, secrets, or `admin_update_token.txt`.

## Versioning and reconstruction strategy

Git should allow reconstruction of the program writing process from both code and documentation.

Recommended branches:
- `feature/ui-polish`
- `feature/benchmark-comparison`
- `feature/portfolio-composition`
- `feature/llm-orchestration`

Recommended tags:
- `v0.1-bootstrap`
- `v0.2-data-import-chart`
- `v0.3-llm-feedback`
- `v0.4-technical-indicators-ui`
- `v0.5-analytics-overlays-stable`
