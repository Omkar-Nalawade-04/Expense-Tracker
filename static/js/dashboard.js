/**
 * Spendr - Dashboard Specific JavaScript
 */

document.addEventListener('DOMContentLoaded', function () {
  if (typeof dashboardChartsData === 'undefined') return;

  function renderAllDashboardCharts() {
    // 1. Income vs Expense Bar Chart
    if (dashboardChartsData.bar && document.getElementById('incomeExpenseChart')) {
      initBarChart(
        'incomeExpenseChart',
        dashboardChartsData.bar.labels,
        dashboardChartsData.bar.income,
        dashboardChartsData.bar.expense
      );
    }

    // 2. Expense Category Doughnut Chart
    if (dashboardChartsData.doughnut && document.getElementById('categoryDoughnutChart')) {
      initDoughnutChart(
        'categoryDoughnutChart',
        dashboardChartsData.doughnut.labels,
        dashboardChartsData.doughnut.data,
        dashboardChartsData.doughnut.colors
      );
    }

    // 3. Monthly Expense Trend Line Chart
    if (dashboardChartsData.line && document.getElementById('expenseTrendChart')) {
      initLineChart(
        'expenseTrendChart',
        dashboardChartsData.line.labels,
        dashboardChartsData.line.cumulative,
        dashboardChartsData.line.daily
      );
    }
  }

  // Initial render
  renderAllDashboardCharts();

  // Re-render when theme changes to update grid/text colors
  window.addEventListener('spendrThemeChanged', function () {
    renderAllDashboardCharts();
  });
});

