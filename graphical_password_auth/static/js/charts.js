/* Chart.js charts. All data comes from json_script blocks rendered by Django
   from real database queries – nothing is hard-coded here. */
(function () {
  "use strict";
  if (!window.Chart) {
    return;
  }
  const Chart = window.Chart;
  const COLORS = {
    blue: "#2563eb",
    indigo: "#6366f1",
    green: "#22c55e",
    red: "#ef4444",
    amber: "#f59e0b",
    grid: "rgba(148, 163, 184, 0.16)",
  };

  Chart.defaults.font.family = "Inter, 'Segoe UI', system-ui, sans-serif";
  Chart.defaults.font.size = 12;
  Chart.defaults.color = "#64748b";
  Chart.defaults.maintainAspectRatio = false;
  Chart.defaults.animation.duration = 900;
  Chart.defaults.animation.easing = "easeOutQuart";
  Chart.defaults.plugins.legend.position = "bottom";
  Chart.defaults.plugins.legend.labels.usePointStyle = true;
  Chart.defaults.plugins.legend.labels.pointStyle = "rectRounded";
  Chart.defaults.plugins.legend.labels.boxHeight = 8;
  Chart.defaults.plugins.legend.labels.padding = 16;
  Chart.defaults.plugins.tooltip.backgroundColor = "#0f172a";
  Chart.defaults.plugins.tooltip.padding = 10;
  Chart.defaults.plugins.tooltip.cornerRadius = 8;
  Chart.defaults.plugins.tooltip.titleFont = { weight: "600" };
  Chart.defaults.plugins.tooltip.boxPadding = 4;

  const read = (id) => {
    const el = document.getElementById(id);
    return el ? JSON.parse(el.textContent) : null;
  };

  /* Vertical gradient that fades a colour towards the bottom of the chart. */
  function gradient(context, color) {
    const { ctx, chartArea } = context.chart;
    if (!chartArea) {
      return color;
    }
    const fill = ctx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
    fill.addColorStop(0, color);
    fill.addColorStop(1, color + "99");
    return fill;
  }

  const valueAxis = { beginAtZero: true, ticks: { precision: 0 }, grid: { color: COLORS.grid }, border: { display: false } };
  const categoryAxis = (maxTicks) => ({
    grid: { display: false },
    border: { display: false },
    ticks: { maxRotation: 0, autoSkip: true, maxTicksLimit: maxTicks },
  });

  function dailyChart(canvasId, data) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !data) {
      return;
    }
    const bar = { borderRadius: 6, borderSkipped: false, maxBarThickness: 22 };
    new Chart(canvas, {
      type: "bar",
      data: {
        labels: data.labels,
        datasets: [
          { ...bar, label: "Successful", data: data.success, backgroundColor: (c) => gradient(c, COLORS.green) },
          { ...bar, label: "Failed", data: data.failed, backgroundColor: (c) => gradient(c, COLORS.red) },
        ],
      },
      options: {
        interaction: { mode: "index", intersect: false },
        scales: { x: { ...categoryAxis(10), stacked: true }, y: { ...valueAxis, stacked: true } },
      },
    });
  }

  dailyChart("evalDaily", read("eval-daily"));
  dailyChart("adminDaily", read("admin-daily"));

  const stats = read("admin-stats");
  const outcome = document.getElementById("adminOutcome");
  if (outcome && stats) {
    new Chart(outcome, {
      type: "doughnut",
      data: {
        labels: ["Successful", "Failed"],
        datasets: [{
          data: [stats.successful_attempts, stats.failed_attempts],
          backgroundColor: [COLORS.green, COLORS.red],
          borderColor: "#fff",
          borderWidth: 3,
          hoverOffset: 6,
          borderRadius: 6,
        }],
      },
      options: { cutout: "74%", animation: { animateRotate: true, duration: 1100 } },
    });
  }

  const reg = read("admin-registrations");
  const regCanvas = document.getElementById("adminRegistrations");
  if (regCanvas && reg) {
    new Chart(regCanvas, {
      type: "bar",
      data: {
        labels: reg.labels,
        datasets: [{
          label: "New users",
          data: reg.counts,
          backgroundColor: (c) => gradient(c, COLORS.indigo),
          borderRadius: 5,
          maxBarThickness: 14,
        }],
      },
      options: { plugins: { legend: { display: false } }, scales: { x: categoryAxis(8), y: valueAxis } },
    });
  }

  const cats = read("admin-categories");
  const catCanvas = document.getElementById("adminCategories");
  if (catCanvas && cats) {
    new Chart(catCanvas, {
      type: "bar",
      data: {
        labels: cats.labels,
        datasets: [
          { label: "Active images", data: cats.images, backgroundColor: COLORS.blue, borderRadius: 5, maxBarThickness: 12 },
          { label: "Enrolled users", data: cats.users, backgroundColor: COLORS.amber, borderRadius: 5, maxBarThickness: 12 },
        ],
      },
      options: {
        indexAxis: "y",
        interaction: { mode: "index", intersect: false },
        scales: { x: valueAxis, y: { grid: { display: false }, border: { display: false } } },
      },
    });
  }
})();
