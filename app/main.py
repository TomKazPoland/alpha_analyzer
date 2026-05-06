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
from .llm.openai_client import generate_llm_feedback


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

    chart = {
        "dates": [row["price_date"] for row in filtered_rows],
        "close": closes,
        "trend": [round(v, 6) for v in trend_values],
        "period": period,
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

    @app.get("/api/instrument/<symbol>/llm-feedback")
    def instrument_llm_feedback(symbol: str):
        period = normalize_period(request.args.get("period"))
        conn = connect(app.config["DB_PATH"])
        try:
            analysis = build_instrument_analysis(conn, symbol, period)
            if analysis is None:
                abort(404)

            prompt = (
                "Jesteś ostrożnym analitykiem finansowym. "
                "Na podstawie danych aplikacji Alpha Analyzer napisz krótki komentarz po polsku. "
                "Nie dawaj rekomendacji inwestycyjnej kup/sprzedaj. "
                "Skup się na trendzie, odchyleniu ceny od trendu i ryzykach interpretacji.\n\n"
                f"Symbol: {symbol}\n"
                f"Okres: {period}\n"
                f"Nazwa: {analysis.get('name', symbol)}\n"
                f"Ostatnia data: {analysis.get('latest_date')}\n"
                f"Ostatnia cena: {analysis.get('latest_close')}\n"
                f"Wartość trendu: {analysis.get('latest_trend')}\n"
                f"Gap percent vs trend: {analysis.get('gap_percent')}\n"
                f"Liczba punktów w okresie: {analysis.get('price_row_count_period')}\n"
            )

            feedback = generate_llm_feedback(prompt)
            return jsonify({
                "status": "ok",
                "symbol": symbol,
                "period": period,
                "feedback": feedback,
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
