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

    const closePoints = buildPoints(data.close, chartArea, minVal, maxVal);
    const trendPoints = buildPoints(data.trend, chartArea, minVal, maxVal);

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

async function loadLlmFeedback() {
  const root = document.getElementById("chart-root");
  if (!root) return;

  const statusEl = document.getElementById("llm-feedback-status");
  const textEl = document.getElementById("llm-feedback-text");
  const llmUrl = root.dataset.llmUrl;

  if (!statusEl || !textEl || !llmUrl) return;

  try {
    statusEl.textContent = "Loading LLM comment...";
    const resp = await fetch(llmUrl);
    const data = await resp.json();

    if (!resp.ok || data.status !== "ok") {
      throw new Error(data.error || `HTTP ${resp.status}`);
    }

    textEl.textContent = data.feedback;
    statusEl.textContent = `LLM comment loaded for ${data.symbol}, period ${data.period}`;
  } catch (err) {
    statusEl.textContent = `LLM comment load failed: ${err.message}`;
    textEl.textContent = "";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  loadInstrumentChart();
  loadLlmFeedback();
});
