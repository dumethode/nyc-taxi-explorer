let hourlyChart = null;
let boroughChart = null;
let paymentChart = null;
let distanceChart = null;

const CHART_COLORS = {
    blue: '#0066CC',
    orange: '#FF6B35',
    gray: '#2C3E50',
    lightBlue: '#3498DB',
    lightOrange: '#FF8C69',
    green: '#27AE60',
    yellow: '#F39C12',
    purple: '#9B59B6'
};

function createHourlyChart(data) {
    const ctx = document.getElementById('hourly-chart').getContext('2d');

    if (hourlyChart) {
        hourlyChart.destroy();
    }

    const hours = data.map(d => {
        const hour = d.pickup_hour;
        if (hour === 0) return '12 AM';
        if (hour < 12) return `${hour} AM`;
        if (hour === 12) return '12 PM';
        return `${hour - 12} PM`;
    });

    const tripCounts = data.map(d => d.trip_count);

    hourlyChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: hours,
            datasets: [{
                label: 'Number of Trips',
                data: tripCounts,
                backgroundColor: CHART_COLORS.blue,
                borderColor: CHART_COLORS.blue,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: CHART_COLORS.gray,
                    padding: 12,
                    titleFont: {
                        size: 14,
                        family: 'Montserrat'
                    },
                    bodyFont: {
                        size: 13,
                        family: 'Montserrat'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        font: {
                            family: 'Montserrat'
                        }
                    }
                },
                x: {
                    ticks: {
                        font: {
                            family: 'Montserrat'
                        }
                    }
                }
            }
        }
    });
}

function createBoroughChart(data) {
    const ctx = document.getElementById('borough-chart').getContext('2d');

    if (boroughChart) {
        boroughChart.destroy();
    }

    const boroughs = data.map(d => d.borough);
    const revenues = data.map(d => d.total_revenue);

    const colors = [
        CHART_COLORS.blue,
        CHART_COLORS.orange,
        CHART_COLORS.green,
        CHART_COLORS.yellow,
        CHART_COLORS.purple
    ];

    boroughChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: boroughs,
            datasets: [{
                label: 'Total Revenue',
                data: revenues,
                backgroundColor: colors,
                borderColor: '#ffffff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            family: 'Montserrat',
                            size: 12
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    backgroundColor: CHART_COLORS.gray,
                    padding: 12,
                    titleFont: {
                        size: 14,
                        family: 'Montserrat'
                    },
                    bodyFont: {
                        size: 13,
                        family: 'Montserrat'
                    },
                    callbacks: {
                        label: function (context) {
                            const label = context.label || '';
                            const value = formatCurrency(context.parsed);
                            return `${label}: ${value}`;
                        }
                    }
                }
            }
        }
    });
}

function createPaymentChart(data) {
    const ctx = document.getElementById('payment-chart').getContext('2d');

    if (paymentChart) {
        paymentChart.destroy();
    }

    const paymentTypes = data.map(d => d.payment_name);
    const tripCounts = data.map(d => d.trip_count);

    paymentChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: paymentTypes,
            datasets: [{
                label: 'Number of Trips',
                data: tripCounts,
                backgroundColor: [
                    CHART_COLORS.blue,
                    CHART_COLORS.orange,
                    CHART_COLORS.green,
                    CHART_COLORS.yellow,
                    CHART_COLORS.purple,
                    CHART_COLORS.lightBlue
                ],
                borderColor: '#ffffff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            family: 'Montserrat',
                            size: 12
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    backgroundColor: CHART_COLORS.gray,
                    padding: 12,
                    titleFont: {
                        size: 14,
                        family: 'Montserrat'
                    },
                    bodyFont: {
                        size: 13,
                        family: 'Montserrat'
                    },
                    callbacks: {
                        label: function (context) {
                            const label = context.label || '';
                            const value = formatNumber(context.parsed);
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((context.parsed / total) * 100).toFixed(1);
                            return `${label}: ${value} trips (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

async function createDistanceChart() {
    const ctx = document.getElementById('distance-chart').getContext('2d');

    if (distanceChart) {
        distanceChart.destroy();
    }

    const trips = await API.getTrips({}, 1000);

    if (!trips || !trips.success) {
        return;
    }

    const distances = trips.trips.map(t => t.trip_distance);

    const bins = [0, 1, 2, 5, 10, 20, 50];
    const binCounts = new Array(bins.length - 1).fill(0);
    const binLabels = [];

    for (let i = 0; i < bins.length - 1; i++) {
        binLabels.push(`${bins[i]}-${bins[i + 1]} mi`);
    }

    distances.forEach(distance => {
        for (let i = 0; i < bins.length - 1; i++) {
            if (distance >= bins[i] && distance < bins[i + 1]) {
                binCounts[i]++;
                break;
            }
        }
    });

    distanceChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: binLabels,
            datasets: [{
                label: 'Number of Trips',
                data: binCounts,
                backgroundColor: CHART_COLORS.orange,
                borderColor: CHART_COLORS.orange,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: CHART_COLORS.gray,
                    padding: 12,
                    titleFont: {
                        size: 14,
                        family: 'Montserrat'
                    },
                    bodyFont: {
                        size: 13,
                        family: 'Montserrat'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        font: {
                            family: 'Montserrat'
                        }
                    }
                },
                x: {
                    ticks: {
                        font: {
                            family: 'Montserrat'
                        }
                    }
                }
            }
        }
    });
}

async function loadAllCharts() {
    try {
        const hourlyData = await API.getHourlyStats();
        if (hourlyData && hourlyData.success) {
            createHourlyChart(hourlyData.statistics);
        }

        const boroughData = await API.getBoroughStats();
        if (boroughData && boroughData.success) {
            createBoroughChart(boroughData.statistics);
        }

        const paymentData = await API.getPaymentStats();
        if (paymentData && paymentData.success) {
            createPaymentChart(paymentData.statistics);
        }

        await createDistanceChart();

    } catch (error) {
        console.error('Error loading charts:', error);
    }
}