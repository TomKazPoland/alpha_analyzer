from __future__ import annotations

from datetime import date

from .source_fetcher import get_official_source_extract


STAGE_DEFINITIONS = {
    "stage_1": {
        "title": "Stage 1 — Formal Parent / Master Fund Identification",
        "description": "Identify the formally confirmed legal Parent/Master/Underlying fund using official evidence only.",
    },
    "stage_2a": {
        "title": "Stage 2A — Portfolio / Wallet Structure",
        "description": "Analyze top holdings, sector/geographic structure, concentration, style and currency exposure.",
    },
    "stage_2b": {
        "title": "Stage 2B — Historical Analysis",
        "description": "Analyze historical return, volatility, drawdowns and typical movement ranges.",
    },
    "stage_2c": {
        "title": "Stage 2C — Geopolitical Analysis",
        "description": "Assess current geopolitical risks and their impact on markets and the fund.",
    },
    "stage_2d1": {
        "title": "Stage 2D/1 — Macroeconomic Analysis",
        "description": "Assess rates, inflation, growth, liquidity, sentiment and global market conditions.",
    },
    "stage_2d2": {
        "title": "Stage 2D/2 — Probabilistic Analysis",
        "description": "Estimate statistical and scenario-adjusted probabilities of upside and downside moves.",
    },
    "stage_2d3": {
        "title": "Stage 2D/3 — Scenario Analysis",
        "description": "Build bullish, neutral and bearish scenarios with assigned probabilities.",
    },
    "stage_2d4": {
        "title": "Stage 2D/4 — Quant / Risk Desk Analysis",
        "description": "Use volatility, beta, VaR, drawdowns and tail-risk observations.",
    },
    "stage_3": {
        "title": "Stage 3 — Institutional Style Interpretation",
        "description": "Interpret results through analytical styles similar to major investment institutions.",
    },
    "stage_4": {
        "title": "Stage 4 — Contrarian Analysis",
        "description": "Identify where consensus may be wrong and which risks or opportunities are underpriced.",
    },
    "stage_5": {
        "title": "Stage 5 — Final Summary",
        "description": "Combine all methods into final probabilities, risk factors, range and conclusion.",
    },
}

ALL_STAGE_KEYS = list(STAGE_DEFINITIONS.keys())


def _as_float(value: object, default: float) -> float:
    try:
        return float(str(value).replace(",", ".").replace("%", "").strip())
    except Exception:
        return default


def _as_int(value: object, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(float(str(value).strip()))
    except Exception:
        parsed = default
    return max(minimum, min(maximum, parsed))


def normalize_selected_stages(raw_stages: object) -> list[str]:
    if not isinstance(raw_stages, list):
        return ["stage_1"]

    stages = [str(item).strip() for item in raw_stages]
    if "all" in stages or "ALL" in stages:
        return ALL_STAGE_KEYS[:]

    selected = [stage for stage in stages if stage in STAGE_DEFINITIONS]
    return selected or ["stage_1"]


def build_advanced_fund_prompt(symbol: str, period: str, analysis: dict, payload: dict) -> tuple[str, dict]:
    selected_stages = normalize_selected_stages(payload.get("stages"))

    fund_child = str(payload.get("fund_child") or analysis.get("instrument", {}).get("name") or symbol).strip()
    today = str(payload.get("today") or date.today().isoformat()).strip()
    time_horizon_months = _as_int(payload.get("time_horizon_months"), 3, 1, 120)
    target_upside_percent = _as_float(payload.get("target_upside_percent"), 3.0)
    target_downside_percent = _as_float(payload.get("target_downside_percent"), -3.0)
    max_words = _as_int(payload.get("max_words"), 600, 100, 4000)
    custom_question = str(payload.get("custom_question") or "").strip()

    selected_stage_titles = "\n".join(
        f"- {STAGE_DEFINITIONS[key]['title']}: {STAGE_DEFINITIONS[key]['description']}"
        for key in selected_stages
    )

    source_data = get_official_source_extract(symbol)
    if source_data.get("available"):
        official_source_context = f"""
OFFICIAL SOURCE EXTRACT:
- Source name: {source_data.get("name")}
- Source type: {source_data.get("source_type")}
- Source URL: {source_data.get("url")}
- Full extracted text chars: {source_data.get("text_chars")}
- Injected extract chars: {source_data.get("extract_chars")}

{source_data.get("extract")}
""".strip()
    else:
        official_source_context = f"""
OFFICIAL SOURCE EXTRACT:
No official source text was injected.
Reason: {source_data.get("reason")}
""".strip()

    analysis_context = f"""
APPLICATION CONTEXT FROM ALPHA ANALYZER:
- Symbol: {symbol}
- Period: {period}
- Instrument name: {analysis.get("instrument", {}).get("name", symbol)}
- Provider: {analysis.get("instrument", {}).get("provider")}
- Currency: {analysis.get("instrument", {}).get("currency")}
- Latest date: {analysis.get("latest_date")}
- Latest close: {analysis.get("latest_close")}
- Latest trend: {analysis.get("latest_trend")}
- Latest gap percent vs trend: {analysis.get("latest_gap_percent")}
- Total price rows: {analysis.get("price_row_count_total")}
- Filtered price rows: {analysis.get("price_row_count_filtered")}
""".strip()

    prompt = f"""
# ADVANCED FUND ANALYSIS PROMPT — PARENT / MASTER FUND + MULTI-LAYER INVESTMENT ANALYSIS

# ROLE

Act as:
- an institutional-grade investment analysis system,
- a senior capital markets analyst,
- a technical analysis expert,
- a macro/geopolitical analyst,
- and a portfolio structure specialist with 20 years of experience in investment funds, Parent–Child fund structures, market cycles, and institutional portfolio analysis.

Your task is to perform a STRICT, EVIDENCE-BASED analysis.

IMPORTANT ACCESS LIMITATION:
You are running inside a backend API call.
You do NOT have web browsing, internet search, document retrieval, PDF access, or external-source access unless source text, links, or documents are explicitly provided in this prompt.
Never claim that you searched, checked, reviewed, accessed, found, or verified external sources unless their content was explicitly provided in the prompt.
If required sources were not provided, say clearly:
"I did not search the internet and I do not have access to external documents in this API context."

DO NOT GUESS.
DO NOT ASSUME.
DO NOT SELECT “MOST SIMILAR” FUNDS.
ONLY USE FORMALLY CONFIRMED INFORMATION.

If confidence is below 90% at any stage:
- explicitly state uncertainty,
- explain why,
- and STOP that stage if required data cannot be verified.

All analysis must reflect the situation as of:
{today}

# INPUT VARIABLES

FUNDUSZ_CHILD = {fund_child}
FUNDUSZ_PARENT = to be formally determined in Stage 1 if selected and evidence is available
TODAY = {today}
TIME_HORIZON_MONTHS = {time_horizon_months}
TARGET_UPSIDE_PERCENT = +{abs(target_upside_percent)}%
TARGET_DOWNSIDE_PERCENT = -{abs(target_downside_percent)}%
MAX_WORDS_PER_SELECTED_STAGE = {max_words}

CRITICAL RESPONSE RULES:
- ABSOLUTE HARD LIMIT: maximum {max_words} words for THIS STAGE response.
- Be highly compressed, concrete and information-dense.
- NO long introductions.
- NO summaries repeating previous sections.
- NO generic financial explanations.
- NO marketing wording.
- NO prose/filler/small talk.
- Use short bullet points or compact tables only.
- If information is missing: return only "NOT PROVIDED IN SOURCE".
- NEVER infer or imply missing information.
- Forbidden words when evidence missing:
  implied, likely, probably, possibly, assumed, typically, generally, usually, inferred.
- If explicit evidence is absent, STOP at absence.
- Prefer factual fields over narrative paragraphs.
- Stop immediately after answering requested fields.
- Never exceed MAX_WORDS_PER_SELECTED_STAGE.

FIELD LOCKING MODE:
- Treat each requested item as a separate evidence field.
- For every field return ONLY:
  FIELD_NAME: VALUE
  SOURCE_STATUS: EXPLICIT / NOT PROVIDED IN SOURCE
- If exact evidence is missing, VALUE must be exactly:
  NOT PROVIDED IN SOURCE
- Do NOT paraphrase missing evidence.
- Do NOT interpret broad mandate statements as portfolio facts.
- Do NOT convert general strategy text into sector/geography/currency/holding facts.
- Do NOT add explanatory sentences after NOT PROVIDED IN SOURCE.

{analysis_context}

{official_source_context}

# SELECTED STAGES TO EXECUTE

{selected_stage_titles}

# STAGE 1 — FORMAL PARENT / MASTER FUND IDENTIFICATION

Execute this section ONLY if selected.

Your FIRST task is to identify the REAL legal/formal Parent/Master/Underlying fund for FUNDUSZ_CHILD.

You MUST determine this ONLY using:
- prospectus,
- KIID/KID,
- statutory documents,
- annual/semiannual reports,
- official distributor data,
- official fund documentation,
- official management company documentation.

ABSOLUTELY FORBIDDEN:
- choosing a fund based on similar chart,
- similar name,
- similar strategy,
- similar sector exposure,
- internet guesses,
- “probably related” assumptions.

You must determine:
1. Official Parent/Master/Underlying fund name.
2. Fund class/share class if applicable.
3. ISIN.
4. Management company.
5. Official evidence/source used.
6. Exact wording or paraphrased evidence proving Parent relationship.
7. Confidence level 0–100% for EACH field separately:
- Parent identity confidence,
- Share class confidence,
- ISIN confidence,
- Historical NAV data confidence.

8. Whether at least 5 years of historical valuation/NAV data are available.

IMPORTANT CONFIDENCE RULES:
- Never use a single global confidence score for the whole Stage 1.
- Confidence must be field-specific.
- If ISIN/share class/history are missing, their confidence MUST be downgraded separately.
- You may still assign 100% confidence ONLY to Parent identity if directly confirmed by official wording.
- Never imply full certainty for fields not explicitly present in provided evidence.
- NEVER use words like: likely, probably, normally, assumed, typically, most likely in formal identification fields.
- If evidence is missing, explicitly state: "not formally confirmed in provided evidence".
- For any missing field use ONLY:
  "NOT PROVIDED IN SOURCE"
- Do NOT add assumptions, explanations, industry knowledge, historical context or educated guesses.
- Do NOT infer currencies, managers, hedging, domicile, benchmark or asset structure unless explicitly present in source text.
- If a field is absent in the source, STOP at absence.
- Never complete missing data using financial knowledge or prior training knowledge.

If NO formally confirmed Parent can be identified:
- STOP this stage,
- explain why,
- list missing information.

Additionally:
- compare FUNDUSZ_CHILD vs FUNDUSZ_PARENT,
- assess similarity of valuation changes, volatility, investment structure, portfolio allocation, currency exposure, hedging, fees, replication method.
- provide similarity score 1–100%.
- explain divergences.

# STAGE 2 — INVESTMENT ANALYSIS OF FUNDUSZ_PARENT

Proceed with Stage 2 sections ONLY if they were selected.
If Stage 1 was not selected or Parent cannot be formally verified, state the limitation clearly and continue only where possible using available data.

Estimate probability of:
- upside move TARGET_UPSIDE_PERCENT
- downside move TARGET_DOWNSIDE_PERCENT
within TIME_HORIZON_MONTHS.

The report must resemble a professional institutional investment report.

Always distinguish:
- historical/statistical probability,
- scenario-weighted probability,
- expert-adjusted probability,
- confidence/reliability of the forecast.

# STAGE 2A — PORTFOLIO / WALLET STRUCTURE

Execute ONLY if selected.
If portfolio data are available:
- determine 5 largest positions,
- sector structure,
- geographic structure,
- concentration level,
- style exposure,
- currency exposure.
Assess diversification quality, concentration risk, sector/country dependency and macro dependency.

# STAGE 2B — HISTORICAL ANALYSIS

Execute ONLY if selected.
Analyze:
- average monthly return,
- volatility,
- typical drawdowns,
- maximum quarterly upside/downside,
- stress-period behavior.
Estimate typical movement ranges for 1, 2, 3, 5 and 8 months.
Present results in table format.

# STAGE 2C — GEOPOLITICAL ANALYSIS

Execute ONLY if selected.
Analyze current geopolitical situation and market impact.
Include:
- international conflicts,
- trade tensions,
- sanctions,
- energy policy,
- elections,
- monetary policy divergence,
- US–China tensions,
- EU policy,
- supply-chain risks,
- AI/technology concentration risks,
- commodity risks,
- Taiwan-related risks if relevant.
Be highly specific: mention countries, regions, sectors and mechanisms.

# STAGE 2D/1 — MACROECONOMIC ANALYSIS

Execute ONLY if selected.
Include:
- interest rates,
- inflation,
- economic growth,
- labor market,
- investor sentiment,
- liquidity conditions,
- central bank policy,
- global equity market conditions.
Assess whether macro environment is bullish, neutral or bearish.

# STAGE 2D/2 — PROBABILISTIC ANALYSIS

Execute ONLY if selected.
Estimate:
- historical volatility,
- beta vs major indices,
- market correlation,
- statistical distribution of returns.
Calculate:
- probability of upside move TARGET_UPSIDE_PERCENT,
- probability of downside move TARGET_DOWNSIDE_PERCENT.
Clearly distinguish statistical, scenario-adjusted and expert-adjusted probability.

# STAGE 2D/3 — SCENARIO ANALYSIS

Execute ONLY if selected.
Build:
- bullish scenario,
- base/neutral scenario,
- bearish scenario.
For each scenario define:
- global market behavior,
- sector reactions,
- monetary policy,
- capital flows,
- geopolitical triggers,
- expected fund reaction.
Assign probability to each scenario. Total probability MUST equal 100%.

# STAGE 2D/4 — QUANT / RISK DESK ANALYSIS

Execute ONLY if selected.
Use:
- volatility,
- beta,
- Value at Risk,
- historical drawdowns,
- downside risk,
- stress behavior,
- tail-risk observations.
Create:
- probability distribution table,
- expected range of returns,
- tail-risk assessment.

# STAGE 3 — INSTITUTIONAL STYLE INTERPRETATION

Execute ONLY if selected.
Interpret results through analytical styles SIMILAR TO:
- Goldman Sachs,
- BlackRock,
- Bridgewater,
- Berkshire Hathaway.

IMPORTANT:
Do NOT claim these institutions actually produced such forecasts.
Instead simulate how analysts with similar analytical philosophies might interpret the data.

# STAGE 4 — CONTRARIAN ANALYSIS

Execute ONLY if selected.
1. Determine current market consensus regarding this type of fund.
2. Perform contrarian analysis:
- where market may be wrong,
- underestimated risks,
- underestimated upside scenarios,
- positioning imbalances,
- sentiment extremes,
- crowded trades.

# STAGE 5 — FINAL SUMMARY

Execute ONLY if selected.
Combine selected analyses.
Present:
1. Table summarizing all methods.
2. Average probability of upside, downside and neutral behavior.
3. Most probable valuation range.
4. Main risks.
5. Main bullish factors.
6. Main bearish factors.
7. Forecast reliability/confidence score.
8. Final investment conclusion.

# CUSTOM USER QUESTION

{custom_question if custom_question else "No additional custom question provided."}

# FINAL SAFETY RULES

- Never invent Parent/Master fund.
- Never hide uncertainty.
- Never present assumptions as facts.
- Clearly separate facts, estimates, probabilities, opinions and scenario assumptions.
- If data quality is weak, explicitly downgrade confidence.
- If historical data are insufficient, explicitly state limitations.
- If reliable calculation is impossible, explain why instead of guessing.
- ABSOLUTE RULE: never exceed {max_words} words for the currently executed stage.
""".strip()

    metadata = {
        "selected_stages": selected_stages,
        "max_words": max_words,
        "time_horizon_months": time_horizon_months,
        "target_upside_percent": abs(target_upside_percent),
        "target_downside_percent": -abs(target_downside_percent),
    }
    return prompt, metadata
