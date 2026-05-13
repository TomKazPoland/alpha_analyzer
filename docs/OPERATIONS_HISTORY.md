# Operations History — Alpha Analyzer

## Alp9 stabilization

Key events:
- Safety snapshot created: `/home/potrzebuje/Projects/alpha_analyzer/archive/alp9_safety_snapshot_20260512_180328.tar.gz`
- API technical indicators verified.
- Mobile layout reviewed as acceptable.
- Tablet layout reviewed as good.
- Market state `waiting...` issue fixed.
- Local stabilization commit created: `edbfeff`

## Implemented during Alp8/Alp9 stabilization

- Technical indicators table.
- ATH overlay.
- Drawdown visualization.
- Trend channel.
- Momentum badge.
- Market state summary.
- Mobile/tablet visual validation.
- LLM analysis stabilization.

## Fixed defects

- Market state `waiting...` runtime issue.
- `renderMarketStateBox()` existed but was not called.
- HTML/CSS market box rendering defects.
- Diagnostic API parse bug caused by incorrect stdin usage.

## Documentation package validation

Before copying `alpha_docs/` into repo root, package diagnostics found missing markers:
- technical_indicators
- PATCH_OK != UI_OK
- admin token
- Benchmark
- Portfolio
- Informational interpretation
- feature/benchmark-comparison

These were added in version 2 of the documentation package.

## Known operational lessons

- Plain `python` is not reliable on the server.
- Use real Passenger Python path.
- Quoted heredocs are required for JS/Python-safe scripts.
- `PATCH_OK` does not mean UI is correct.
- Browser hard refresh and console check are required for UI work.
