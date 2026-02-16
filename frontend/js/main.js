document.addEventListener('DOMContentLoaded', async function () {
    console.log('NYC Taxi Data Explorer initialized');

    await loadOverviewStats();
    await loadAllCharts();
    await loadInsights();
    await loadRankedTrips();

    setupEventListeners();
});

async function loadOverviewStats() {
    try {
        const stats = await API.getStats();

        if (stats && stats.success) {
            const data = stats.statistics;

            document.getElementById('total-trips').textContent = formatNumber(data.total_trips);
            document.getElementById('total-revenue').textContent = formatCurrency(data.total_revenue);
            document.getElementById('avg-fare').textContent = formatCurrency(data.avg_fare);
            document.getElementById('avg-distance').textContent = formatDistance(data.avg_distance);
        }
    } catch (error) {
        console.error('Error loading overview stats:', error);
    }
}

async function loadInsights() {
    try {
        const hourlyData = await API.getHourlyStats();
        const boroughData = await API.getBoroughStats();
        const paymentData = await API.getPaymentStats();

        if (hourlyData && hourlyData.success) {
            generatePeakHoursInsight(hourlyData.statistics);
        }

        if (boroughData && boroughData.success) {
            generateBoroughInsight(boroughData.statistics);
        }

        if (paymentData && paymentData.success) {
            generatePaymentInsight(paymentData.statistics);
        }

    } catch (error) {
        console.error('Error loading insights:', error);
    }
}

function generatePeakHoursInsight(data) {
    const sortedByTrips = data.slice().sort((a, b) => b.trip_count - a.trip_count);
    const peakHour = sortedByTrips[0];
    const secondPeak = sortedByTrips[1];
    const lowestHour = sortedByTrips[sortedByTrips.length - 1];

    const peakHourLabel = formatHour(peakHour.pickup_hour);
    const secondPeakLabel = formatHour(secondPeak.pickup_hour);
    const lowestHourLabel = formatHour(lowestHour.pickup_hour);

    const html = `
        <p>The busiest hour for taxi trips is <span class="insight-highlight">${peakHourLabel}</span> 
        with ${formatNumber(peakHour.trip_count)} trips, followed by ${secondPeakLabel} 
        with ${formatNumber(secondPeak.trip_count)} trips.</p>
        
        <p>The average fare during peak hour is <span class="insight-highlight">${formatCurrency(peakHour.avg_fare)}</span>, 
        suggesting high demand increases prices.</p>
        
        <p>The quietest hour is ${lowestHourLabel} with only ${formatNumber(lowestHour.trip_count)} trips.</p>
    `;

    document.getElementById('insight-peak-hours').innerHTML = html;
}

function generateBoroughInsight(data) {
    const sortedByRevenue = data.slice().sort((a, b) => b.total_revenue - a.total_revenue);
    const topBorough = sortedByRevenue[0];
    const secondBorough = sortedByRevenue[1];

    const totalRevenue = data.reduce((sum, b) => sum + b.total_revenue, 0);
    const topPercentage = ((topBorough.total_revenue / totalRevenue) * 100).toFixed(1);

    const html = `
        <p><span class="insight-highlight">${topBorough.borough}</span> generates the most revenue 
        with ${formatCurrency(topBorough.total_revenue)}, accounting for ${topPercentage}% of total revenue.</p>
        
        <p>The average trip in ${topBorough.borough} costs ${formatCurrency(topBorough.avg_fare)} 
        and covers ${formatDistance(topBorough.avg_distance)}.</p>
        
        <p>${secondBorough.borough} follows with ${formatCurrency(secondBorough.total_revenue)} in total revenue.</p>
    `;

    document.getElementById('insight-boroughs').innerHTML = html;
}

function generatePaymentInsight(data) {
    const sortedByCount = data.slice().sort((a, b) => b.trip_count - a.trip_count);
    const topPayment = sortedByCount[0];

    const totalTrips = data.reduce((sum, p) => sum + p.trip_count, 0);
    const topPercentage = ((topPayment.trip_count / totalTrips) * 100).toFixed(1);

    const creditCard = data.find(p => p.payment_name === 'Credit card');
    const cash = data.find(p => p.payment_name === 'Cash');

    let tipComparison = '';
    if (creditCard && cash) {
        tipComparison = `<p>Interestingly, credit card users tip an average of 
        <span class="insight-highlight">${creditCard.avg_tip_percentage.toFixed(1)}%</span>, 
        while cash payers tip ${cash.avg_tip_percentage.toFixed(1)}%.</p>`;
    }

    const html = `
        <p><span class="insight-highlight">${topPayment.payment_name}</span> is the most popular 
        payment method, used in ${topPercentage}% of all trips.</p>
        
        <p>The average fare for ${topPayment.payment_name} payments is 
        ${formatCurrency(topPayment.avg_fare)}.</p>
        
        ${tipComparison}
    `;

    document.getElementById('insight-payments').innerHTML = html;
}

async function loadRankedTrips(rankBy = 'fare', order = 'desc') {
    try {
        const tbody = document.getElementById('trips-tbody');
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">Loading ranked trips...</td></tr>';

        const data = await API.getRankedTrips(rankBy, order, 20);

        if (data && data.success) {
            displayRankedTrips(data.trips);
            displayAlgorithmInfo(data.algorithm_stats, data.rank_by, data.order);
        } else {
            tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">Failed to load trips</td></tr>';
        }
    } catch (error) {
        console.error('Error loading ranked trips:', error);
        const tbody = document.getElementById('trips-tbody');
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">Error loading trips</td></tr>';
    }
}

function displayRankedTrips(trips) {
    const tbody = document.getElementById('trips-tbody');
    tbody.innerHTML = '';

    if (!trips || trips.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">No trips found matching filters</td></tr>';
        return;
    }

    trips.forEach((trip, index) => {
        const row = document.createElement('tr');

        row.innerHTML = `
            <td>${index + 1}</td>
            <td>${trip.pickup_zone || 'Unknown'}</td>
            <td>${trip.dropoff_zone || 'Unknown'}</td>
            <td>${formatDistance(trip.trip_distance)}</td>
            <td>${formatDuration(trip.trip_duration_minutes)}</td>
            <td>${formatCurrency(trip.total_amount)}</td>
            <td>${trip.tip_percentage ? trip.tip_percentage.toFixed(1) + '%' : 'N/A'}</td>
        `;

        tbody.appendChild(row);
    });
}

function displayAlgorithmInfo(stats, rankBy, order) {
    const infoDiv = document.getElementById('algorithm-info');

    const rankLabel = {
        'fare': 'Fare Amount',
        'distance': 'Trip Distance',
        'duration': 'Trip Duration',
        'tip': 'Tip Percentage'
    }[rankBy];

    const orderLabel = order === 'desc' ? 'Highest to Lowest' : 'Lowest to Highest';

    infoDiv.innerHTML = `
        <strong>Custom QuickSort Algorithm Applied</strong><br>
        Ranked by: ${rankLabel} (${orderLabel})<br>
        Performance: ${formatNumber(stats.comparisons)} comparisons, ${formatNumber(stats.swaps)} swaps<br>
        Time Complexity: O(n log n) | Space Complexity: O(log n)
    `;
}

function setupEventListeners() {
    document.getElementById('apply-filters').addEventListener('click', applyFilters);
    document.getElementById('reset-filters').addEventListener('click', resetFilters);
    document.getElementById('apply-ranking').addEventListener('click', applyRanking);
}

async function applyFilters() {
    console.log('Apply filters clicked');

    const filters = {
        min_fare: document.getElementById('min-fare').value,
        max_fare: document.getElementById('max-fare').value,
        pickup_borough: document.getElementById('borough-filter').value,
        payment_type: document.getElementById('payment-type').value
    };

    Object.keys(filters).forEach(key => {
        if (!filters[key]) delete filters[key];
    });

    console.log('Applying filters:', filters);

    try {
        const tbody = document.getElementById('trips-tbody');
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">Loading filtered trips...</td></tr>';

        const data = await API.getTrips(filters, 100);

        console.log('Filter response:', data);

        if (data && data.success && data.trips) {
            displayFilteredTrips(data.trips);
        } else {
            tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">No trips found matching filters</td></tr>';
        }
    } catch (error) {
        console.error('Error applying filters:', error);
        const tbody = document.getElementById('trips-tbody');
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">Error loading filtered trips</td></tr>';
    }
}

function displayFilteredTrips(trips) {
    const tbody = document.getElementById('trips-tbody');
    tbody.innerHTML = '';

    if (!trips || trips.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">No trips found matching your filters. Try adjusting the criteria.</td></tr>';
        return;
    }

    const algorithmInfo = document.getElementById('algorithm-info');
    algorithmInfo.innerHTML = `<strong>Showing ${trips.length} trips matching your filters</strong>`;

    trips.forEach((trip, index) => {
        const row = document.createElement('tr');

        row.innerHTML = `
            <td>${index + 1}</td>
            <td>${trip.pickup_zone || 'Unknown'}</td>
            <td>${trip.dropoff_zone || 'Unknown'}</td>
            <td>${formatDistance(trip.trip_distance)}</td>
            <td>${formatDuration(trip.trip_duration_minutes)}</td>
            <td>${formatCurrency(trip.total_amount)}</td>
            <td>${trip.tip_percentage ? trip.tip_percentage.toFixed(1) + '%' : 'N/A'}</td>
        `;

        tbody.appendChild(row);
    });
}

function resetFilters() {
    console.log('Reset filters clicked');

    document.getElementById('min-fare').value = '';
    document.getElementById('max-fare').value = '';
    document.getElementById('borough-filter').value = '';
    document.getElementById('payment-type').value = '';

    loadRankedTrips();
}

async function applyRanking() {
    console.log('Apply ranking clicked');

    const rankBy = document.getElementById('rank-by').value;
    const order = document.getElementById('rank-order').value;

    console.log('Ranking by:', rankBy, order);

    await loadRankedTrips(rankBy, order);
}

function formatHour(hour) {
    if (hour === 0) return '12 AM';
    if (hour < 12) return `${hour} AM`;
    if (hour === 12) return '12 PM';
    return `${hour - 12} PM`;
}