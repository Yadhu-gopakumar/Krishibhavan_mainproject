document.addEventListener('DOMContentLoaded', function() {
    const canvas = document.getElementById('weatherChart');
    if (!canvas) return;

    // Grab Django data from the canvas dataset attributes
    const chartDataUrl = canvas.dataset.url;
    const labelTemp = canvas.dataset.labelTemp;
    const labelRain = canvas.dataset.labelRain;

    fetch(chartDataUrl)
      .then(r => r.json())
      .then(data => {
        // Hide loader
        document.getElementById('chart-loader').style.display = 'none'; 
        
        const ctx = canvas.getContext('2d');
        new Chart(ctx, {
          type: 'line',
          data: {
            labels: data.labels,
            datasets: [{
              label: labelTemp, // Uses translated string
              data: data.temps,
              borderColor: '#ef4444',
              backgroundColor: 'rgba(239, 68, 68, 0.05)',
              fill: true,
              tension: 0.4,
              pointRadius: 0
            }, {
              label: labelRain, // Uses translated string
              data: data.rains,
              borderColor: '#3b82f6',
              tension: 0.4,
              pointRadius: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false, 
            resizeDelay: 200, 
            plugins: {
              legend: {
                display: true,
                position: 'bottom',
                labels: { boxWidth: 12, padding: 20 }
              }
            },
            scales: {
              x: { grid: { display: false }, ticks: { autoSkip: true, maxRotation: 0 } },
              y: { border: { display: false }, beginAtZero: true }
            }
          }
        });
      })
      .catch(error => console.error("Error loading chart data:", error));
});