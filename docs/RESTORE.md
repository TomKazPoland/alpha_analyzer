# Restore and Reconstruction — Alpha Analyzer

## Purpose

This document describes what is needed to reconstruct Alpha Analyzer from code and runtime state.

## Source of truth split

GitHub/repository contains:

- source code;
- templates;
- static files;
- documentation;
- agent rules;
- architecture notes;
- decisions;
- changelog;
- operations history.

Server runtime contains:

- SQLite database;
- secrets;
- admin token;
- logs;
- archive snapshots;
- uploaded CSV source files;
- Passenger `.htaccess` runtime configuration.

A full restore requires both layers.

## Repository restore

Clone or checkout the repository branch/tag that represents the desired state.

Current branch used during Alp9:

```text
feature/llm-feedback
```

Current stable baseline before documentation refresh:

```text
edbfeff
Stabilize Alpha Analyzer technical indicators and LLM analysis UI
```

## Runtime restore requirements

Required runtime paths:

```text
/home/potrzebuje/Projects/alpha_analyzer
/home/potrzebuje/public_html/apps/alpha-analyzer
/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python
/home/potrzebuje/Projects/alpha_analyzer/data/alpha_analyzer.db
/home/potrzebuje/Projects/Secrets/chatgpt.php
/home/potrzebuje/Projects/alpha_analyzer/data/admin_update_token.txt
/home/potrzebuje/ftphost/2709_n_d.csv
```

## Passenger restore

Expected `.htaccess`:

```text
PassengerAppRoot "/home/potrzebuje/Projects/alpha_analyzer"
PassengerBaseURI "/apps/alpha-analyzer"
PassengerPython "/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python"
PassengerStartupFile wsgi.py
```

## Restart after restore

```bash
touch /home/potrzebuje/Projects/alpha_analyzer/tmp/restart.txt
```

## Smoke tests after restore

```bash
curl -s -I "https://potrzebuje.pl/apps/alpha-analyzer/health" | head -8
curl -s -I "https://potrzebuje.pl/apps/alpha-analyzer/instrument/2709.n" | head -8
curl -s "https://potrzebuje.pl/apps/alpha-analyzer/api/instrument/2709.n/chart?period=12M"
```

## Alp9 safety snapshot

Known snapshot:

```text
/home/potrzebuje/Projects/alpha_analyzer/archive/alp9_safety_snapshot_20260512_180328.tar.gz
```

It contains source copies, diffs, `.htaccess` copy and DB copy, but not secrets or admin token.

## Verification rule

Do not consider restore complete until:

- app starts;
- `/health` returns HTTP 200;
- instrument page returns HTTP 200;
- chart API returns `technical_indicators`;
- browser UI renders the chart;
- Market state is not stuck on `waiting...`;
- browser console has no JavaScript errors.
