const data = window.analysisData;
const chartFont = { family: "Space Mono", size: 10 };

const scoreCanvas = document.getElementById("scoreChart");
if (scoreCanvas) {
  new Chart(scoreCanvas, {
    type: "line",
    data: {
      labels: data.labels,
      datasets: [
        {
          label: "Normalized anomaly score",
          data: data.scores,
          borderColor: "#2563eb",
          backgroundColor: "rgba(37,99,235,.08)",
          fill: true,
          borderWidth: 1.5,
          pointRadius: data.scores.map((_, i) =>
            data.statuses[i] === "Intrusion" ? 4 : 0,
          ),
          pointBackgroundColor: data.scores.map((_, i) =>
            data.statuses[i] === "Intrusion" ? "#d24b4b" : "#2563eb",
          ),
          pointBorderColor: "#fff",
          pointBorderWidth: 1,
          tension: 0.18,
        },
        {
          label: "Threshold",
          data: data.labels.map(() => data.threshold),
          borderColor: "#b87912",
          borderDash: [5, 5],
          borderWidth: 1,
          pointRadius: 0,
        },
      ],
    },
    options: {
      maintainAspectRatio: false,
      interaction: { mode: "nearest", intersect: false },
      scales: {
        x: {
          title: {
            display: true,
            text: "WINDOW",
            color: "#8895a8",
            font: chartFont,
          },
          ticks: { color: "#8895a8", maxTicksLimit: 10, font: chartFont },
          grid: { color: "#edf0f4" },
        },
        y: {
          min: 0,
          max: 1,
          title: {
            display: true,
            text: "ANOMALY SCORE",
            color: "#8895a8",
            font: chartFont,
          },
          ticks: { color: "#8895a8", font: chartFont },
          grid: { color: "#edf0f4" },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "#172033",
          padding: 12,
          callbacks: {
            label: (context) =>
              `${context.dataset.label}: ${Number(context.raw).toFixed(4)}`,
          },
        },
      },
    },
  });
}

const splitCanvas = document.getElementById("splitChart");
if (splitCanvas) {
  new Chart(splitCanvas, {
    type: "doughnut",
    data: {
      labels: ["Normal", "Intrusion"],
      datasets: [
        {
          data: [data.normal, data.intrusion],
          backgroundColor: ["#2563eb", "#d24b4b"],
          borderWidth: 5,
          borderColor: "#fff",
        },
      ],
    },
    options: {
      maintainAspectRatio: false,
      cutout: "72%",
      plugins: {
        legend: {
          position: "bottom",
          labels: {
            color: "#69758a",
            font: chartFont,
            usePointStyle: true,
            padding: 18,
          },
        },
      },
    },
  });
}

const drawer = document.getElementById("detail-drawer");
document.querySelectorAll(".filter-button").forEach((button) =>
  button.addEventListener("click", () => {
    document
      .querySelectorAll(".filter-button")
      .forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    const showIntrusions = button.dataset.filter === "intrusion";
    document.querySelectorAll(".result-row").forEach((row) => {
      row.hidden = showIntrusions && row.dataset.status !== "Intrusion";
    });
  }),
);
const closeDrawer = () => drawer && drawer.classList.remove("open");
document.querySelectorAll(".result-row").forEach((row) =>
  row.addEventListener("click", () => {
    document.getElementById("drawer-title").textContent =
      `Window ${row.dataset.window}`;
    document.getElementById("drawer-score").textContent = Number(
      row.dataset.score,
    ).toFixed(4);
    document.getElementById("drawer-raw-error").textContent = Number(
      row.dataset.rawError,
    ).toFixed(6);
    document.getElementById("drawer-normalized-score").textContent = Number(
      row.dataset.score,
    ).toFixed(4);
    document.getElementById("drawer-window").textContent = row.dataset.window;
    document.getElementById("drawer-threshold").textContent = Number(
      row.dataset.threshold,
    ).toFixed(4);
    document.getElementById("drawer-margin").textContent = (
      Number(row.dataset.score) - Number(row.dataset.threshold)
    ).toFixed(4);
    document.getElementById("drawer-record-count").textContent =
      Number(row.dataset.endRecord) - Number(row.dataset.startRecord) + 1;
    const status = document.getElementById("drawer-status");
    status.textContent = row.dataset.status.toUpperCase();
    status.style.color =
      row.dataset.status === "Intrusion" ? "#d24b4b" : "#172033";
    drawer.classList.add("open");
  }),
);
document.getElementById("drawer-close")?.addEventListener("click", closeDrawer);
drawer?.addEventListener("click", (event) => {
  if (event.target === drawer) closeDrawer();
});
