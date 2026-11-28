/**
 * Spendr - Chart.js Visualizations
 */

let spendrBarChart = null;
let spendrDoughnutChart = null;
let spendrLineChart = null;

function getChartColors() {
  const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
  return {
    text: isDark ? '#94a3b8' : '#64748b',
    grid: isDark ? 'rgba(255, 255, 255, 0.06)' : 'rgba(0, 0, 0, 0.06)',
    cardBg: isDark ? '#131d31' : '#ffffff',
    income: '#10b981',
    expense: '#f43f5e',
    accent: '#3b82f6',
    purple: '#8b5cf6'
  };
}

function initBarChart(canvasId, labels, incomeData, expenseData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  if (spendrBarChart) {
    spendrBarChart.destroy();
  }

  const c = getChartColors();

  spendrBarChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Income (₹)',
          data: incomeData,
          backgroundColor: c.income,
          borderRadius: 6,
          barPercentage: 0.6,
          categoryPercentage: 0.6
        },
        {
          label: 'Expense (₹)',
          data: expenseData,
          backgroundColor: c.expense,
          borderRadius: 6,
          barPercentage: 0.6,
          categoryPercentage: 0.6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
          labels: {
            color: c.text,
            font: { family: 'Inter', size: 12, weight: 600 },
            usePointStyle: true,
            boxWidth: 8
          }
        },
        tooltip: {
          backgroundColor: c.cardBg,
          titleColor: c.text,
          bodyColor: c.text,
          borderColor: c.grid,
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: function (context) {
              let label = context.dataset.label || '';
              if (label) label += ': ';
              label += '₹' + Number(context.parsed.y).toLocaleString('en-IN', { minimumFractionDigits: 2 });
              return label;
            }
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: c.text, font: { family: 'Inter', size: 11 } }
        },
        y: {
          grid: { color: c.grid },
          ticks: {
            color: c.text,
            font: { family: 'Inter', size: 11 },
            callback: function (val) {
              return '₹' + val.toLocaleString('en-IN');
            }
          }
        }
      }
    }
  });

  return spendrBarChart;
}

function initDoughnutChart(canvasId, labels, data, colorsList) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  if (spendrDoughnutChart) {
    spendrDoughnutChart.destroy();
  }

  const c = getChartColors();

  spendrDoughnutChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: colorsList && colorsList.length ? colorsList : [
          '#f97316', '#06b6d4', '#ec4899', '#eab308', '#a855f7',
          '#3b82f6', '#ef4444', '#6366f1', '#14b8a6', '#94a3b8'
        ],
        borderWidth: 2,
        borderColor: c.cardBg,
        hoverOffset: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '72%',
      plugins: {
        legend: {
          position: 'right',
          labels: {
            color: c.text,
            font: { family: 'Inter', size: 11, weight: 500 },
            usePointStyle: true,
            boxWidth: 8,
            padding: 12
          }
        },
        tooltip: {
          backgroundColor: c.cardBg,
          titleColor: c.text,
          bodyColor: c.text,
          borderColor: c.grid,
          borderWidth: 1,
          padding: 10,
          callbacks: {
            label: function (context) {
              const label = context.label || '';
              const val = Number(context.parsed).toLocaleString('en-IN', { minimumFractionDigits: 2 });
              return ` ${label}: ₹${val}`;
            }
          }
        }
      }
    }
  });

  return spendrDoughnutChart;
}

function initLineChart(canvasId, labels, cumulativeData, dailyData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  if (spendrLineChart) {
    spendrLineChart.destroy();
  }

  const c = getChartColors();

  spendrLineChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Cumulative Expense (₹)',
          data: cumulativeData,
          borderColor: c.accent,
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          fill: true,
          tension: 0.35,
          borderWidth: 2.5,
          pointRadius: 3,
          pointHoverRadius: 6
        },
        {
          label: 'Daily Expense (₹)',
          data: dailyData,
          borderColor: c.purple,
          backgroundColor: 'transparent',
          borderDash: [4, 4],
          tension: 0.2,
          borderWidth: 1.5,
          pointRadius: 2
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
          labels: {
            color: c.text,
            font: { family: 'Inter', size: 12, weight: 600 },
            usePointStyle: true,
            boxWidth: 8
          }
        },
        tooltip: {
          backgroundColor: c.cardBg,
          titleColor: c.text,
          bodyColor: c.text,
          borderColor: c.grid,
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: function (context) {
              return ` ${context.dataset.label}: ₹${Number(context.parsed.y).toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
            }
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: c.text, font: { family: 'Inter', size: 10 } }
        },
        y: {
          grid: { color: c.grid },
          ticks: {
            color: c.text,
            font: { family: 'Inter', size: 11 },
            callback: function (val) {
              return '₹' + val.toLocaleString('en-IN');
            }
          }
        }
      }
    }
  });

  return spendrLineChart;
}

