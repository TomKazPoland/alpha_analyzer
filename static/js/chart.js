function drawLine(ctx, points, color, lineWidth) {
  if (!points.length) return;
  ctx.beginPath();
  ctx.strokeStyle = color;
  ctx.lineWidth = lineWidth;
  ctx.moveTo(points[0].x, points[0].y);
  for (let i = 1; i < points.length; i++) {
    ctx.lineTo(points[i].x, points[i].y);
  }
  ctx.stroke();
}

function buildPoints(values, chartArea, minVal, maxVal) {
  const count = values.length;
  const points = [];
  const xSpan = chartArea.right - chartArea.left;
  const ySpan = chartArea.bottom - chartArea.top;
  const denom = (maxVal - minVal) || 1;

  for (let i = 0; i < count; i++) {
    const x = count === 1
      ? chartArea.left + (xSpan / 2)
      : chartArea.left + (i * xSpan / (count - 1));
    const y = chartArea.bottom - ((values[i] - minVal) / denom) * ySpan;
    points.push({ x, y });
  }
  return points;
}

function drawTrendChannel(ctx, closeValues, trendValues, chartArea, minVal, maxVal) {
  if (!closeValues.length || !trendValues.length || closeValues.length !== trendValues.length) return;

  const deviations = closeValues.map(function(value, index) {
    const trend = trendValues[index] || value;
    return Math.abs(value - trend);
  });

  const avgDeviation = deviations.reduce(function(sum, value) {
    return sum + value;
  }, 0) / deviations.length;

  if (!Number.isFinite(avgDeviation) || avgDeviation <= 0) return;

  const upperValues = trendValues.map(function(value) { return value + avgDeviation; });
  const lowerValues = trendValues.map(function(value) { return value - avgDeviation; });

  const upperPoints = buildPoints(upperValues, chartArea, minVal, maxVal);
  const lowerPoints = buildPoints(lowerValues, chartArea, minVal, maxVal);

  ctx.save();
  ctx.beginPath();
  ctx.fillStyle = "rgba(37, 99, 235, 0.08)";

  upperPoints.forEach(function(point, index) {
    if (index === 0) {
      ctx.moveTo(point.x, point.y);
    } else {
      ctx.lineTo(point.x, point.y);
    }
  });

  lowerPoints.slice().reverse().forEach(function(point) {
    ctx.lineTo(point.x, point.y);
  });

  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawDrawdownZone(ctx, chartArea, athValue, currentValue, minVal, maxVal) {
  const denom = (maxVal - minVal) || 1;

  const athY = chartArea.bottom - ((athValue - minVal) / denom) * (chartArea.bottom - chartArea.top);
  const currentY = chartArea.bottom - ((currentValue - minVal) / denom) * (chartArea.bottom - chartArea.top);

  const topY = Math.min(athY, currentY);
  const height = Math.abs(currentY - athY);

  ctx.save();
  ctx.fillStyle = "rgba(220, 38, 38, 0.10)";
  ctx.fillRect(chartArea.left, topY, chartArea.right - chartArea.left, height);
  ctx.restore();
}

function drawHorizontalValueLine(ctx, chartArea, value, minVal, maxVal, label) {
  const denom = (maxVal - minVal) || 1;
  const y = chartArea.bottom - ((value - minVal) / denom) * (chartArea.bottom - chartArea.top);

  ctx.save();
  ctx.beginPath();
  ctx.setLineDash([6, 4]);
  ctx.strokeStyle = "#666";
  ctx.lineWidth = 1;
  ctx.moveTo(chartArea.left, y);
  ctx.lineTo(chartArea.right, y);
  ctx.stroke();

  ctx.setLineDash([]);
  ctx.fillStyle = "#444";
  ctx.font = "12px sans-serif";
  ctx.fillText(label + ": " + Number(value).toFixed(2), chartArea.left + 8, y - 6);
  ctx.restore();
}

function drawAxes(ctx, canvas, chartArea, minVal, maxVal, firstDate, lastDate, period) {
  ctx.strokeStyle = "#333";
  ctx.lineWidth = 1;

  ctx.beginPath();
  ctx.moveTo(chartArea.left, chartArea.top);
  ctx.lineTo(chartArea.left, chartArea.bottom);
  ctx.lineTo(chartArea.right, chartArea.bottom);
  ctx.stroke();

  ctx.fillStyle = "#111";
  ctx.font = "12px sans-serif";
  ctx.fillText(String(maxVal.toFixed(2)), 10, chartArea.top + 5);
  ctx.fillText(String(minVal.toFixed(2)), 10, chartArea.bottom);
  ctx.fillText(firstDate, chartArea.left, canvas.height - 10);
  const rightText = `${lastDate} (${period})`;
  const textWidth = ctx.measureText(rightText).width;
  ctx.fillText(rightText, chartArea.right - textWidth, canvas.height - 10);
}

function buildMomentumBadge(value) {
  const numeric = Number(value);

  if (Number.isNaN(numeric)) {
    return '<span class="momentum-neutral">N/A</span>';
  }

  if (numeric > 0.15) {
    return '<span class="momentum-positive">Positive momentum</span>';
  }

  if (numeric < -0.15) {
    return '<span class="momentum-negative">Negative momentum</span>';
  }

  return '<span class="momentum-neutral">Neutral momentum</span>';
}

function evaluateMarketHeat(indicators) {
  const rsi = Number(indicators.rsi14 || 0);
  const trendDeviation = Number(indicators.trend_deviation_percent || 0);
  const athDistance = Number(indicators.distance_from_ath_percent || 0);

  if (rsi >= 70 || (trendDeviation > 4 && athDistance > -2)) {
    return {
      className: "market-overbought",
      text: "Market heat: OVERBOUGHT / possible pullback risk"
    };
  }

  if (rsi <= 30 || trendDeviation < -4) {
    return {
      className: "market-oversold",
      text: "Market heat: OVERSOLD / rebound zone possible"
    };
  }

  return {
    className: "market-neutral",
    text: "Market heat: NORMAL"
  };
}

function renderMarketStateBox(indicators) {
  if (!indicators) return;

  const trendEl = document.getElementById("market-trend-state");
  const momentumEl = document.getElementById("market-momentum-state");
  const riskEl = document.getElementById("market-risk-state");
  const heatEl = document.getElementById("market-heat-state");

  if (!trendEl || !momentumEl || !riskEl || !heatEl) return;

  const trendDeviation = Number(indicators.trend_deviation_percent || 0);
  const momentum = Number(indicators.momentum_20d_percent || 0);
  const volatility = Number(indicators.volatility_percent || 0);

  if (trendDeviation > 1) {
    trendEl.className = "market-state-item market-bullish";
    trendEl.textContent = "Trend: Bullish / above trend";
  } else if (trendDeviation < -1) {
    trendEl.className = "market-state-item market-bearish";
    trendEl.textContent = "Trend: Bearish / below trend";
  } else {
    trendEl.className = "market-state-item market-neutral";
    trendEl.textContent = "Trend: Neutral";
  }

  if (momentum > 0.15) {
    momentumEl.className = "market-state-item market-bullish";
    momentumEl.textContent = "Momentum: Positive";
  } else if (momentum < -0.15) {
    momentumEl.className = "market-state-item market-bearish";
    momentumEl.textContent = "Momentum: Negative";
  } else {
    momentumEl.className = "market-state-item market-neutral";
    momentumEl.textContent = "Momentum: Neutral";
  }

  if (volatility > 1.5) {
    riskEl.className = "market-state-item market-bearish";
    riskEl.textContent = "Risk: High volatility";
  } else if (volatility > 0.7) {
    riskEl.className = "market-state-item market-neutral";
    riskEl.textContent = "Risk: Medium volatility";
  } else {
    riskEl.className = "market-state-item market-bullish";
    riskEl.textContent = "Risk: Low volatility";
  }

  const heatState = evaluateMarketHeat(indicators);

  heatEl.className = "market-state-item " + heatState.className;
  heatEl.textContent = heatState.text;
}

function formatIndicatorValue(value, suffix) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "N/A";
  }
  return Number(value).toFixed(4) + (suffix || "");
}

function renderTechnicalIndicators(indicators) {
  const target = document.getElementById("technical-indicators-content");
  if (!target) return;

  if (!indicators || typeof indicators !== "object") {
    target.className = "technical-indicators-empty";
    target.textContent = "Technical indicators are not available in chart API response.";
    return;
  }

  const trendDeviation = Number(indicators.trend_deviation_percent);
  const rsi14 = Number(indicators.rsi14);
  const volatility = Number(indicators.volatility_percent);
  const maxDrawdown = Number(indicators.max_drawdown_percent);
  const distanceFromAth = Number(indicators.distance_from_ath_percent);
  const momentum20d = Number(indicators.momentum_20d_percent);

  const trendMeaning = trendDeviation > 1
    ? '<span class="holder-meaning-positive">Price is clearly above trend: for a holder this supports holding, but not chasing blindly.</span>'
    : trendDeviation < -1
      ? '<span class="holder-meaning-risk">Price is below trend: for a holder this is a caution signal; consider waiting before adding.</span>'
      : '<span class="holder-meaning-neutral">Price is close to trend: for a holder this suggests neutral/hold and observe.</span>';

  const rsiMeaning = rsi14 >= 70
    ? '<span class="holder-meaning-risk">RSI is high: for a holder this may mean overheating; avoid emotional buying.</span>'
    : rsi14 <= 30
      ? '<span class="holder-meaning-info">RSI is low: for a holder this may indicate weakness or possible rebound zone; verify with trend.</span>'
      : '<span class="holder-meaning-neutral">RSI is neutral: for a holder this supports hold/observe rather than urgent action.</span>';

  const volatilityMeaning = volatility > 1
    ? '<span class="holder-meaning-risk">Volatility is elevated: for a holder this means higher short-term risk and wider price swings.</span>'
    : '<span class="holder-meaning-positive">Volatility is moderate: for a holder this supports calmer holding conditions.</span>';

  const drawdownMeaning = maxDrawdown <= -10
    ? '<span class="holder-meaning-risk">Drawdown is deep: for a holder this means risk is material; review position size and time horizon.</span>'
    : maxDrawdown <= -5
      ? '<span class="holder-meaning-neutral">Drawdown is visible but not extreme: for a holder this suggests watch carefully, not panic.</span>'
      : '<span class="holder-meaning-positive">Drawdown is limited: for a holder this supports holding if the broader thesis is intact.</span>';

  const athMeaning = distanceFromAth <= -10
    ? '<span class="holder-meaning-info">Far from ATH: for a holder this may mean recovery potential, but also confirms past weakness.</span>'
    : distanceFromAth <= -3
      ? '<span class="holder-meaning-neutral">Moderately below ATH: for a holder this suggests observe whether price can recover toward highs.</span>'
      : '<span class="holder-meaning-positive">Close to ATH: for a holder this confirms relative strength, but new buying needs caution.</span>';

  const momentumMeaning = momentum20d > 0.15
    ? '<span class="holder-meaning-positive">Momentum is positive: for a holder this supports holding and patience.</span>'
    : momentum20d < -0.15
      ? '<span class="holder-meaning-risk">Momentum is negative: for a holder this is a warning signal; avoid adding until stabilization.</span>'
      : '<span class="holder-meaning-neutral">Momentum is flat: for a holder this suggests wait/observe.</span>';

  const rows = [
    ["Trend deviation", formatIndicatorValue(indicators.trend_deviation_percent, "%"), "Current close versus calculated trend line; positive means above trend.", trendMeaning],
    ["RSI 14", formatIndicatorValue(indicators.rsi14, ""), "Relative Strength Index over 14 periods; around 50 is neutral.", rsiMeaning],
    ["Volatility", formatIndicatorValue(indicators.volatility_percent, "%"), "Recent return variability; higher value means stronger price swings.", volatilityMeaning],
    ["Max drawdown", formatIndicatorValue(indicators.max_drawdown_percent, "%"), "Largest fall from a local peak inside selected period.", drawdownMeaning],
    ["Distance from ATH", formatIndicatorValue(indicators.distance_from_ath_percent, "%"), "Current close versus all-time high in selected API dataset.", athMeaning],
    ["Momentum 20D", formatIndicatorValue(indicators.momentum_20d_percent, "%") + " " + buildMomentumBadge(indicators.momentum_20d_percent), "Current close versus close roughly 20 data points earlier.", momentumMeaning]
  ];

  target.className = "";
  target.innerHTML =
    '<table class="technical-indicators-table">' +
    '<thead><tr><th>Indicator</th><th>Value</th><th>Legend</th><th>Fund holder meaning</th></tr></thead>' +
    '<tbody>' +
    rows.map(function(row) {
      return '<tr><td>' + row[0] + '</td><td>' + row[1] + '</td><td>' + row[2] + '</td><td>' + row[3] + '</td></tr>';
    }).join("") +
    '</tbody></table>';
}

async function loadInstrumentChart() {
  const root = document.getElementById("chart-root");
  if (!root) return;

  const statusEl = document.getElementById("chart-status");
  const preEl = document.getElementById("chart-pre");
  const canvas = document.getElementById("chart-canvas");
  const chartUrl = root.dataset.chartUrl;

  try {
    statusEl.textContent = "Loading chart data...";
    const resp = await fetch(chartUrl);
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}`);
    }
    const data = await resp.json();

    const values = data.close.concat(data.trend);
    const minVal = Math.min(...values);
    const maxVal = Math.max(...values);

    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const chartArea = {
      left: 70,
      right: canvas.width - 20,
      top: 20,
      bottom: canvas.height - 40
    };

    drawAxes(
      ctx,
      canvas,
      chartArea,
      minVal,
      maxVal,
      data.dates[0],
      data.dates[data.dates.length - 1],
      data.period
    );

    const athValue = Math.max(...data.close);
    const currentClose = data.close[data.close.length - 1];

    drawDrawdownZone(ctx, chartArea, athValue, currentClose, minVal, maxVal);
    drawHorizontalValueLine(ctx, chartArea, athValue, minVal, maxVal, "ATH");

    const closePoints = buildPoints(data.close, chartArea, minVal, maxVal);
    const trendPoints = buildPoints(data.trend, chartArea, minVal, maxVal);

    drawTrendChannel(ctx, data.close, data.trend, chartArea, minVal, maxVal);

    drawLine(ctx, closePoints, "#1f5fd1", 2);
    drawLine(ctx, trendPoints, "#d12f2f", 2);

    const lines = [];
    lines.push("DATE         | CLOSE    | TREND");
    lines.push("-------------------------------------");
    for (let i = 0; i < data.dates.length; i++) {
      const d = String(data.dates[i]).padEnd(12, " ");
      const c = String(data.close[i]).padEnd(8, " ");
      const t = String(data.trend[i]).padEnd(8, " ");
      lines.push(`${d} | ${c} | ${t}`);
    }
    preEl.textContent = lines.join("\n");
    renderTechnicalIndicators(data.technical_indicators);
    renderMarketStateBox(data.technical_indicators);

    statusEl.textContent = `Chart loaded: ${data.dates.length} rows, period ${data.period}`;
  } catch (err) {
    statusEl.textContent = `Chart load failed: ${err.message}`;
    const canvas = document.getElementById("chart-canvas");
    if (canvas) {
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
  }
}

function initLlmFeedbackForm() {
  const root = document.getElementById("chart-root");
  if (!root) return;

  const toggleBtn = document.getElementById("llm-feedback-toggle");
  const formPanel = document.getElementById("llm-feedback-form-panel");
  const submitBtn = document.getElementById("llm-feedback-submit");
  const statusEl = document.getElementById("llm-feedback-status");
  const textEl = document.getElementById("llm-feedback-text");
  const llmUrl = root.dataset.llmUrl;

  if (!toggleBtn || !formPanel || !submitBtn || !statusEl || !textEl || !llmUrl) return;

  toggleBtn.addEventListener("click", () => {
    formPanel.classList.toggle("hidden");
  });

  const allCheckbox = formPanel.querySelector('input[name="llm-stage"][value="all"]');
  if (allCheckbox) {
    allCheckbox.addEventListener("change", () => {
      if (allCheckbox.checked) {
        formPanel.querySelectorAll('input[name="llm-stage"]').forEach((item) => {
          if (item.value !== "all") item.checked = false;
        });
      }
    });
  }

  formPanel.querySelectorAll('input[name="llm-stage"]').forEach((item) => {
    if (item.value !== "all") {
      item.addEventListener("change", () => {
        if (item.checked && allCheckbox) {
          allCheckbox.checked = false;
        }
      });
    }
  });

  submitBtn.addEventListener("click", async () => {
    const stages = Array.from(formPanel.querySelectorAll('input[name="llm-stage"]:checked'))
      .map((item) => item.value);

    if (!stages.length) {
      statusEl.textContent = "Select at least one LLM analysis stage.";
      return;
    }

    const payload = {
      stages,
      fund_child: document.getElementById("llm-fund-child")?.value || "",
      today: document.getElementById("llm-today")?.value || "",
      time_horizon_months: document.getElementById("llm-time-horizon")?.value || "3",
      target_upside_percent: document.getElementById("llm-upside")?.value || "3",
      target_downside_percent: document.getElementById("llm-downside")?.value || "-3",
      max_words: document.getElementById("llm-max-words")?.value || "600",
      custom_question: document.getElementById("llm-custom-question")?.value || ""
    };

    try {
      submitBtn.disabled = true;
      statusEl.textContent = "Running advanced LLM analysis...";
      textEl.textContent = "";

      const resp = await fetch(llmUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
      });

      const data = await resp.json();

      if (!resp.ok || data.status !== "ok") {
        throw new Error(data.error || `HTTP ${resp.status}`);
      }

      textEl.textContent = data.feedback;
      const stageCount = data.prompt_meta?.selected_stages?.length || stages.length;
      statusEl.textContent = `LLM analysis completed for ${data.symbol}, period ${data.period}, stages: ${stageCount}`;
    } catch (err) {
      statusEl.textContent = `LLM analysis failed: ${err.message}`;
      textEl.textContent = "";
    } finally {
      submitBtn.disabled = false;
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  loadInstrumentChart();
  initLlmFeedbackForm();
});
