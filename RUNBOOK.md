# RUNBOOK — Alpha Analyzer

Operational manual for the application.

---

## PATHS

- app root: /home/potrzebuje/Projects/alpha_analyzer
- tmp global: /home/potrzebuje/tmp
- logs: /home/potrzebuje/Projects/alpha_analyzer/logs
- archive: /home/potrzebuje/Projects/alpha_analyzer/archive
- db: /home/potrzebuje/Projects/alpha_analyzer/data/alpha_analyzer.db

---

## CURRENT STATUS

Bootstrap only.
Public routing / Passenger mount not switched yet.

---

## RESTART

touch /home/potrzebuje/Projects/alpha_analyzer/tmp/restart.txt

---

## RULES

- do not assume runtime
- backup before change
- keep logs and docs in repo
- use idempotent scripts where possible
