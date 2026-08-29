/**
 * Chart.js 연동 차트 렌더링 모듈
 */

let populationChartInstance = null;

/**
 * 24시간 인구 혼잡도 예측 선 그래프 렌더링
 * @param {Object} predictionData
 */
function renderPopulationChart(predictionData) {
  const ctx = document.getElementById("chart-population");
  if (!ctx) return;

  if (!predictionData || !predictionData.hourlyPredict) {
    if (populationChartInstance) {
      populationChartInstance.destroy();
      populationChartInstance = null;
    }
    return;
  }

  const hourlyList = predictionData.hourlyPredict;
  const labels = hourlyList.map(item => item.hour);
  const dataValues = hourlyList.map(item => item.ppltn);

  // 기존 차트가 있으면 파괴
  if (populationChartInstance) {
    populationChartInstance.destroy();
  }

  // 그라디언트 배경 생성
  const chartCtx = ctx.getContext("2d");
  const gradient = chartCtx.createLinearGradient(0, 0, 0, 180);
  gradient.addColorStop(0, "rgba(6, 182, 212, 0.4)");
  gradient.addColorStop(1, "rgba(6, 182, 212, 0.0)");

  populationChartInstance = new Chart(chartCtx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [
        {
          label: "예측 인구수(명)",
          data: dataValues,
          borderColor: "#06b6d4",
          borderWidth: 2,
          backgroundColor: gradient,
          fill: true,
          tension: 0.35,
          pointRadius: 2,
          pointHoverRadius: 5,
          pointBackgroundColor: "#22d3ee",
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          mode: "index",
          intersect: false,
          callbacks: {
            label: function (context) {
              const val = context.parsed.y;
              const congest = hourlyList[context.dataIndex]?.congestLvl || "";
              return `예측: ${val.toLocaleString()}명 (${congest})`;
            }
          }
        }
      },
      scales: {
        x: {
          grid: { color: "rgba(51, 65, 85, 0.3)" },
          ticks: { color: "#94a3b8", font: { size: 10 }, maxRotation: 0 }
        },
        y: {
          grid: { color: "rgba(51, 65, 85, 0.3)" },
          ticks: {
            color: "#94a3b8",
            font: { size: 10 },
            callback: function (value) {
              return (value / 10000).toFixed(1) + "만";
            }
          }
        }
      }
    }
  });
}

/**
 * 상권 소비 업종 Top 5 프로그래스바 렌더링
 * @param {Array} industryList
 */
function renderIndustryRanking(industryList) {
  const container = document.getElementById("industry-ranking-container");
  if (!container) return;

  if (!industryList || industryList.length === 0) {
    container.innerHTML = `<div class="text-xs text-slate-500 py-2">소비 업종 순위 데이터가 없습니다.</div>`;
    return;
  }

  const maxAmt = Math.max(...industryList.map(item => item.amtSum || 1));

  let html = "";
  industryList.slice(0, 5).forEach((item, idx) => {
    const percent = Math.min(100, Math.round((item.amtSum / maxAmt) * 100));
    const amtLabel = (item.amtSum / 100000000).toFixed(1) + "억원";

    html += `
      <div class="space-y-1">
        <div class="flex justify-between text-xs">
          <span class="text-slate-300 font-medium">${idx + 1}. ${item.rsbNm}</span>
          <span class="text-purple-300 font-bold">${amtLabel}</span>
        </div>
        <div class="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
          <div class="h-full bg-gradient-to-r from-purple-500 to-cyan-400 rounded-full" style="width: ${percent}%;"></div>
        </div>
      </div>
    `;
  });

  container.innerHTML = html;
}
