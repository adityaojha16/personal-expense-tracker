const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function base() {
  Chart.defaults.font.family = 'Inter, system-ui, sans-serif';
  Chart.defaults.color = css('--muted');
  Chart.defaults.borderColor = css('--line');
}
const money = v => Number(v).toLocaleString(undefined, {maximumFractionDigits: 0});
const monthLabel = k => new Date(k + '-01').toLocaleDateString(undefined, {month: 'short', year: '2-digit'});

function trendChart(id, rows) {
  base();
  new Chart(document.getElementById(id), {type: 'bar',
    data: {labels: rows.map(r => monthLabel(r.month)), datasets: [
      {label: 'Income', data: rows.map(r => +r.income), backgroundColor: css('--good'), borderRadius: 6},
      {label: 'Expenses', data: rows.map(r => +r.expense), backgroundColor: css('--bad'), borderRadius: 6}]},
    options: {responsive: true, maintainAspectRatio: false, scales: {y: {ticks: {callback: money}, beginAtZero: true}, x: {grid: {display: false}}},
      plugins: {legend: {position: 'bottom'}}}});
}
function pieChart(id, cats) {
  base();
  if (!cats.length) { document.getElementById(id).parentNode.innerHTML = '<div class="empty">No expenses this month.</div>'; return; }
  new Chart(document.getElementById(id), {type: 'doughnut',
    data: {labels: cats.map(c => c.name), datasets: [{data: cats.map(c => +c.total), backgroundColor: cats.map(c => c.color), borderWidth: 0}]},
    options: {responsive: true, maintainAspectRatio: false, cutout: '62%', plugins: {legend: {position: 'bottom'}}}});
}
function dailyChart(id, labels, data) {
  base();
  new Chart(document.getElementById(id), {type: 'bar',
    data: {labels, datasets: [{label: 'Spent', data, backgroundColor: css('--brand'), borderRadius: 4}]},
    options: {responsive: true, maintainAspectRatio: false, plugins: {legend: {display: false}}, scales: {x: {grid: {display: false}}, y: {beginAtZero: true, ticks: {callback: money}}}}});
}
