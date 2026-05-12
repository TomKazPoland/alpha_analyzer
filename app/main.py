from __future__ import annotations

from datetime import datetime, timedelta
from flask import Flask, render_template, abort, jsonify, request

from .config import Config
from .db import init_db, connect
from .instruments.services import list_active_instruments
from .market_data.repository import (
    count_price_rows_for_symbol,
    get_last_import_runs,
    get_instrument_by_symbol,
    get_price_history_for_symbol,
)
from .market_data.importer import import_csv_file
from .analytics.trend import linear_trend
from .analytics.valuation_gap import gap_percent
import math
from .llm.openai_client import generate_llm_feedback
from .llm.prompt_builder import build_advanced_fund_prompt


PERIOD_DAYS = {
    "1W": 7,
    "1M": 31,
    "3M": 92,
    "6M": 183,
    "12M": 366,
    "24M": 731,
    "36M": 1096,
    "MAX": None,
}

DEFAULT_PERIOD = "12M"


def normalize_period(period: str | None) -> str:
    if not period:
        return DEFAULT_PERIOD
    period = period.upper().strip()
    return period if period in PERIOD_DAYS else DEFAULT_PERIOD


def filter_price_rows_by_period(price_rows, period: str):
    days = PERIOD_DAYS.get(period)
    if days is None:
        return price_rows

    if not price_rows:
        return price_rows

    latest_date = datetime.strptime(price_rows[-1]["price_date"], "%Y-%m-%d").date()
    cutoff = latest_date - timedelta(days=days)

    filtered = [
        row for row in price_rows
        if datetime.strptime(row["price_date"], "%Y-%m-%d").date() >= cutoff
    ]
    return filtered if filtered else price_rows


def build_instrument_analysis(conn, symbol: str, period: str):
    instrument = get_instrument_by_symbol(conn, symbol)
    if instrument is None:
        return None

    all_price_rows = get_price_history_for_symbol(conn, symbol)
    filtered_rows = filter_price_rows_by_period(all_price_rows, period)

    closes = [float(row["close"]) for row in filtered_rows]
    trend_values = linear_trend(closes)

    latest_close = closes[-1] if closes else None
    latest_date = filtered_rows[-1]["price_date"] if filtered_rows else None
    latest_trend = trend_values[-1] if trend_values else None
    latest_gap_percent = (
        round(gap_percent(latest_close, latest_trend), 4)
        if latest_close is not None and latest_trend is not None
        else None
    )

    technical_indicators = {
        "trend_deviation_percent": latest_gap_percent,
        "rsi14": None,
        "volatility_percent": None,
        "max_drawdown_percent": None,
        "distance_from_ath_percent": None,
        "momentum_20d_percent": None,
    }

    if closes:
        ath = max(closes)
        technical_indicators["distance_from_ath_percent"] = (
            round(((latest_close - ath) / ath) * 100, 4)
            if latest_close is not None and ath
            else None
        )

        returns = [
            (closes[i] - closes[i - 1]) / closes[i - 1]
            for i in range(1, len(closes))
            if closes[i - 1]
        ]
        if returns:
            mean_ret = sum(returns) / len(returns)
            variance = sum((r - mean_ret) ** 2 for r in returns) / len(returns)
            technical_indicators["volatility_percent"] = round(math.sqrt(variance) * 100, 4)

        if len(closes) >= 20 and closes[-20]:
            technical_indicators["momentum_20d_percent"] = round(
                ((closes[-1] - closes[-20]) / closes[-20]) * 100,
                4,
            )

        peak = closes[0]
        max_drawdown = 0.0
        for value in closes:
            peak = max(peak, value)
            if peak:
                max_drawdown = min(max_drawdown, ((value - peak) / peak) * 100)
        technical_indicators["max_drawdown_percent"] = round(max_drawdown, 4)

        if len(closes) >= 15:
            gains = []
            losses = []
            for i in range(len(closes) - 14, len(closes)):
                delta = closes[i] - closes[i - 1]
                gains.append(max(delta, 0))
                losses.append(abs(min(delta, 0)))
            avg_gain = sum(gains) / 14
            avg_loss = sum(losses) / 14
            technical_indicators["rsi14"] = (
                100.0 if avg_loss == 0
                else round(100 - (100 / (1 + (avg_gain / avg_loss))), 4)
            )

    chart = {
        "dates": [row["price_date"] for row in filtered_rows],
        "close": closes,
        "trend": [round(v, 6) for v in trend_values],
        "period": period,
        "technical_indicators": technical_indicators,
    }

    return {
        "instrument": dict(instrument),
        "selected_period": period,
        "available_periods": list(PERIOD_DAYS.keys()),
        "latest_close": latest_close,
        "latest_date": latest_date,
        "latest_trend": round(latest_trend, 6) if latest_trend is not None else None,
        "latest_gap_percent": latest_gap_percent,
        "price_row_count_total": len(all_price_rows),
        "price_row_count_filtered": len(filtered_rows),
        "chart": chart,
    }


def create_app() -> Flask:
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(Config)

    init_db(app.config["DB_PATH"])

    @app.get("/")
    def index():
        conn = connect(app.config["DB_PATH"])
        try:
            instruments = list_active_instruments(conn)
            enriched = []
            for item in instruments:
                item_dict = dict(item)
                item_dict["price_rows"] = count_price_rows_for_symbol(conn, item["symbol"])
                enriched.append(item_dict)
            import_runs = get_last_import_runs(conn, limit=5)
            return render_template(
                "dashboard.html",
                title=app.config["APP_TITLE"],
                instruments=enriched,
                import_runs=import_runs,
            )
        finally:
            conn.close()

    @app.get("/instrument/<symbol>")
    def instrument_view(symbol: str):
        period = normalize_period(request.args.get("period"))
        conn = connect(app.config["DB_PATH"])
        try:
            analysis = build_instrument_analysis(conn, symbol, period)
            if analysis is None:
                abort(404)
            return render_template(
                "instrument.html",
                title=f"{app.config['APP_TITLE']} — {symbol}",
                analysis=analysis,
            )
        finally:
            conn.close()

    @app.get("/api/instrument/<symbol>/chart")
    def instrument_chart(symbol: str):
        period = normalize_period(request.args.get("period"))
        conn = connect(app.config["DB_PATH"])
        try:
            analysis = build_instrument_analysis(conn, symbol, period)
            if analysis is None:
                abort(404)
            return jsonify(analysis["chart"])
        finally:
            conn.close()

    @app.route("/api/instrument/<symbol>/llm-feedback", methods=["GET", "POST"])
    def instrument_llm_feedback(symbol: str):
        period = normalize_period(request.args.get("period"))
        conn = connect(app.config["DB_PATH"])
        try:
            analysis = build_instrument_analysis(conn, symbol, period)
            if analysis is None:
                abort(404)

            if request.method == "GET":
                prompt = (
                    "Jesteś ostrożnym analitykiem finansowym. "
                    "Na podstawie danych aplikacji Alpha Analyzer napisz krótki komentarz po polsku. "
                    "Nie dawaj rekomendacji inwestycyjnej kup/sprzedaj. "
                    "Skup się na trendzie, odchyleniu ceny od trendu i ryzykach interpretacji.\n\n"
                    f"Symbol: {symbol}\n"
                    f"Okres: {period}\n"
                    f"Nazwa: {analysis.get('instrument', {}).get('name', symbol)}\n"
                    f"Ostatnia data: {analysis.get('latest_date')}\n"
                    f"Ostatnia cena: {analysis.get('latest_close')}\n"
                    f"Wartość trendu: {analysis.get('latest_trend')}\n"
                    f"Gap percent vs trend: {analysis.get('latest_gap_percent')}\n"
                    f"Liczba punktów w okresie: {analysis.get('price_row_count_filtered')}\n"
                )
                feedback = generate_llm_feedback(prompt, max_output_tokens=160, timeout_seconds=30)
                return jsonify({
                    "status": "ok",
                    "symbol": symbol,
                    "period": period,
                    "feedback": feedback,
                    "mode": "legacy_short_feedback",
                })

            payload = request.get_json(silent=True) or {}
            prompt, prompt_meta = build_advanced_fund_prompt(symbol, period, analysis, payload)

            selected_stages = list(prompt_meta["selected_stages"])
            allowed_stages = {"stage_1"}
            disallowed_stages = [stage for stage in selected_stages if stage not in allowed_stages]
            if disallowed_stages:
                return jsonify({
                    "status": "error",
                    "symbol": symbol,
                    "period": period,
                    "error": "Only Stage 1 is currently enabled. Other stages are visible but disabled until source/data orchestration is validated.",
                    "disallowed_stages": disallowed_stages,
                }), 400

            selected_count = len(selected_stages)
            max_words = int(prompt_meta["max_words"])

            if selected_count <= 1:
                requested_output_tokens = min(1200, max(120, int(max_words * 1.5)))
                feedback = generate_llm_feedback(
                    prompt,
                    max_output_tokens=requested_output_tokens,
                    timeout_seconds=120,
                )
                mode = "advanced_stage_analysis"
                stage_results = []
            else:
                stage_results = []
                feedback_parts = []

                for stage_key in selected_stages:
                    stage_payload = dict(payload)
                    stage_payload["stages"] = [stage_key]

                    stage_prompt, stage_prompt_meta = build_advanced_fund_prompt(
                        symbol,
                        period,
                        analysis,
                        stage_payload,
                    )

                    stage_output_tokens = min(1200, max(120, int(max_words * 1.5)))
                    stage_feedback = generate_llm_feedback(
                        stage_prompt,
                        max_output_tokens=stage_output_tokens,
                        timeout_seconds=120,
                    )

                    stage_results.append({
                        "stage": stage_key,
                        "response_chars": len(stage_feedback),
                        "response_words": len(stage_feedback.split()),
                        "max_words_requested": max_words,
                        "prompt_meta": stage_prompt_meta,
                    })
                    feedback_parts.append(stage_feedback.strip())

                feedback = "\n\n---\n\n".join(feedback_parts)
                mode = "advanced_stage_analysis_orchestrated"

            return jsonify({
                "status": "ok",
                "symbol": symbol,
                "period": period,
                "feedback": feedback,
                "mode": mode,
                "prompt_meta": prompt_meta,
                "stage_results": stage_results,
            })
        except RuntimeError as exc:
            return jsonify({
                "status": "error",
                "symbol": symbol,
                "period": period,
                "error": str(exc),
            }), 502
        finally:
            conn.close()

    @app.get("/admin/update-data-local/<symbol>")
    def update_data_local(symbol: str):
        token_file = app.config.get("ADMIN_UPDATE_TOKEN_FILE")
        provided_token = request.args.get("token", "")

        if not token_file or not token_file.exists():
            return jsonify({"error": "admin token not configured"}), 500

        expected_token = token_file.read_text().strip()
        if provided_token != expected_token:
            return jsonify({"error": "Forbidden"}), 403

        csv_path = app.config["LOCAL_CSV_MAP"].get(symbol)
        if csv_path is None:
            return jsonify({"status": "error", "reason": "symbol_not_mapped", "symbol": symbol}), 404
        if not csv_path.exists():
            return jsonify({"status": "error", "reason": "csv_not_found", "path": str(csv_path)}), 404

        conn = connect(app.config["DB_PATH"])
        try:
            result = import_csv_file(conn, symbol, csv_path)
            analysis = build_instrument_analysis(conn, symbol, DEFAULT_PERIOD)
            return jsonify({
                "status": "ok",
                "symbol": symbol,
                "csv_path": str(csv_path),
                "import_result": result,
                "latest_date": analysis["latest_date"] if analysis else None,
                "latest_close": analysis["latest_close"] if analysis else None,
                "price_row_count": analysis["price_row_count_total"] if analysis else 0,
            })
        finally:
            conn.close()

    @app.get("/health")
    def health():
        return {"status": "ok", "app": app.config["APP_TITLE"]}

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html", title="404"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("errors/500.html", title="500"), 500

    return app
