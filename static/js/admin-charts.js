/* ============================================
   Admin Dashboard Charts
   Interactive charts using Chart.js
   ============================================ */

// Initialize all admin charts when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initSalesChart();
    initProductsChart();
    initRevenueChart();
});

// Sales Chart (Line Chart)
function initSalesChart() {
    const salesCanvas = document.getElementById('sales-chart');
    if (!salesCanvas) return;
    
    // Get data from data attributes
    const labels = JSON.parse(salesCanvas.dataset.labels || '[]');
    const data = JSON.parse(salesCanvas.dataset.values || '[]');
    
    new Chart(salesCanvas, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Sales ($)',
                data: data,
                borderColor: '#d4af37',
                backgroundColor: 'rgba(212, 175, 55, 0.1)',
                borderWidth: 2,
                pointBackgroundColor: '#d4af37',
                pointBorderColor: '#ffffff',
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--pure-white') || '#ffffff',
                        font: {
                            family: "'Inter', sans-serif",
                            size: 12
                        }
                    }
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#d4af37',
                    bodyColor: '#ffffff',
                    borderColor: '#d4af37',
                    borderWidth: 1
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--medium-gray') || '#e5e5e5',
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)',
                        drawBorder: false
                    }
                },
                x: {
                    ticks: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--medium-gray') || '#e5e5e5'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)',
                        drawBorder: false
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

// Products Chart (Bar Chart)
function initProductsChart() {
    const productsCanvas = document.getElementById('products-chart');
    if (!productsCanvas) return;
    
    // Get data from data attributes
    const labels = JSON.parse(productsCanvas.dataset.labels || '[]');
    const data = JSON.parse(productsCanvas.dataset.values || '[]');
    
    new Chart(productsCanvas, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Units Sold',
                data: data,
                backgroundColor: '#d4af37',
                borderRadius: 8,
                barPercentage: 0.7,
                categoryPercentage: 0.8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--pure-white') || '#ffffff',
                        font: {
                            family: "'Inter', sans-serif",
                            size: 12
                        }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#d4af37',
                    bodyColor: '#ffffff',
                    borderColor: '#d4af37',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return `Units Sold: ${context.parsed.y.toLocaleString()}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--medium-gray') || '#e5e5e5',
                        stepSize: 1
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)',
                        drawBorder: false
                    }
                },
                x: {
                    ticks: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--medium-gray') || '#e5e5e5'
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Revenue Chart (Pie/Doughnut Chart)
function initRevenueChart() {
    const revenueCanvas = document.getElementById('revenue-chart');
    if (!revenueCanvas) return;
    
    // Get data from data attributes
    const labels = JSON.parse(revenueCanvas.dataset.labels || '[]');
    const data = JSON.parse(revenueCanvas.dataset.values || '[]');
    
    new Chart(revenueCanvas, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    '#d4af37',
                    '#f5e7b2',
                    '#0a0a0a',
                    '#2a2a2a',
                    '#e5e5e5'
                ],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: getComputedStyle(document.documentElement).getPropertyValue('--pure-white') || '#ffffff',
                        font: {
                            family: "'Inter', sans-serif",
                            size: 12
                        },
                        padding: 15,
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#d4af37',
                    bodyColor: '#ffffff',
                    borderColor: '#d4af37',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: $${value.toLocaleString()} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Helper function to update charts with new data
function updateAdminCharts(chartId, newLabels, newData) {
    const chartCanvas = document.getElementById(chartId);
    if (!chartCanvas) return;
    
    // Get existing chart instance
    const chartInstance = Chart.getChart(chartCanvas);
    if (chartInstance) {
        chartInstance.data.labels = newLabels;
        chartInstance.data.datasets[0].data = newData;
        chartInstance.update();
    }
}

// Export functions for use in admin dashboard
window.updateAdminCharts = updateAdminCharts;