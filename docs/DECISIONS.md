# Decisions — Alpha Analyzer

## Current decisions

### Documentation language

Documentation must be in English.

### Runtime source of truth

Production runtime is defined by Passenger `.htaccess`, not by shell assumptions.

### Python runtime

Use only:

```text
/home/potrzebuje/virtualenv/Projects/alpha_analyzer/3.11/bin/python
```

### API contract naming

The chart API key must remain exactly:

```text
technical_indicators
```

### Git strategy

Git should preserve code, documentation, decisions and reconstruction history.

### Runtime artifacts

Database, logs, archive snapshots, secrets and tokens stay on the server and are not committed.

### UI verification

`PATCH_OK != UI_OK` is a formal project rule.

### Admin token handling

The admin token remains runtime-only and must not be committed.

### Benchmark priority

Benchmark comparison has higher analytical priority than adding more trading-style indicators.

### Portfolio priority

Portfolio composition analytics are required for deeper fund analysis.

### Investment boundary

The product provides informational interpretation, not investment recommendation.
