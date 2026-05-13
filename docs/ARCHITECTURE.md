# Architecture — Alpha Analyzer

## Runtime chain

```text
Browser
-> LiteSpeed
-> Passenger
-> .htaccess
-> Python virtualenv
-> wsgi.py
-> Flask create_app()
-> routes/templates/static JS
```

## Main components

```text
app/main.py
templates/instrument.html
static/js/chart.js
app/llm/openai_client.py
app/llm/prompt_builder.py
app/llm/source_fetcher.py
```

## Data flow

```text
CSV -> SQLite -> Chart API -> JavaScript -> Canvas/Table/UI
```

LLM flow:

```text
UI form -> LLM endpoint -> prompt builder -> source context -> OpenAI -> UI result
```

## Chart API

Returns:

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

## Frontend

`static/js/chart.js` is currently a single-file procedural frontend module.

Current responsibilities:
- canvas chart;
- price line;
- trend line;
- ATH overlay;
- drawdown zone;
- trend channel;
- technical indicators table;
- market state summary;
- LLM form handling.

Future extraction candidates:
- indicator interpretation logic;
- market state logic;
- canvas overlays;
- LLM form logic.

## Future analytical modules

Planned benchmark branch:

```text
feature/benchmark-comparison
```

Planned portfolio branch:

```text
feature/portfolio-composition
```

Benchmark and portfolio modules should be designed as first-class analytical layers rather than visual-only chart overlays.
