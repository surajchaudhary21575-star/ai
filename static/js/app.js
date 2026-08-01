window.renderRankingChart = function(labels, scores) {
  const ctx = document.getElementById('rankingChart');
  if (!ctx) return;
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Match Score',
        data: scores,
        backgroundColor: '#4f46e5'
      }]
    },
    options: {
      responsive: true,
      scales: {
        y: { beginAtZero: true, max: 100 }
      }
    }
  });
};
