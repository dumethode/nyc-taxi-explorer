const API_BASE_URL = 'http://localhost:5000';

const API = {

    async getStats() {
        try {
            console.log('Fetching stats from:', `${API_BASE_URL}/api/stats`);
            const response = await fetch(`${API_BASE_URL}/api/stats`);
            const data = await response.json();
            console.log('Stats data:', data);
            return data;
        } catch (error) {
            console.error('Error fetching stats:', error);
            return null;
        }
    },

    async getHourlyStats() {
        try {
            console.log('Fetching hourly stats...');
            const response = await fetch(`${API_BASE_URL}/api/stats/hourly`);
            const data = await response.json();
            console.log('Hourly data received:', data.count, 'records');
            return data;
        } catch (error) {
            console.error('Error fetching hourly stats:', error);
            return null;
        }
    },

    async getBoroughStats() {
        try {
            console.log('Fetching borough stats...');
            const response = await fetch(`${API_BASE_URL}/api/stats/borough`);
            const data = await response.json();
            console.log('Borough data received:', data);
            return data;
        } catch (error) {
            console.error('Error fetching borough stats:', error);
            return null;
        }
    },

    async getPaymentStats() {
        try {
            console.log('Fetching payment stats...');
            const response = await fetch(`${API_BASE_URL}/api/stats/payment`);
            const data = await response.json();
            console.log('Payment data received:', data);
            return data;
        } catch (error) {
            console.error('Error fetching payment stats:', error);
            return null;
        }
    },

    async getTopRoutes(limit = 10) {
        try {
            const response = await fetch(`${API_BASE_URL}/api/routes/top?limit=${limit}`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error fetching top routes:', error);
            return null;
        }
    },

    async getTrips(filters = {}, limit = 100) {
        try {
            const params = new URLSearchParams();

            if (filters.min_fare) params.append('min_fare', filters.min_fare);
            if (filters.max_fare) params.append('max_fare', filters.max_fare);
            if (filters.pickup_borough) params.append('pickup_borough', filters.pickup_borough);
            if (filters.dropoff_borough) params.append('dropoff_borough', filters.dropoff_borough);
            if (filters.payment_type) params.append('payment_type', filters.payment_type);
            if (limit) params.append('limit', limit);

            console.log('Fetching trips with filters:', filters);
            const response = await fetch(`${API_BASE_URL}/api/trips?${params}`);
            const data = await response.json();
            console.log('Trips data received:', data);
            return data;
        } catch (error) {
            console.error('Error fetching trips:', error);
            return null;
        }
    },

    async getRankedTrips(rankBy = 'fare', order = 'desc', limit = 20) {
        try {
            const params = new URLSearchParams({
                rank_by: rankBy,
                order: order,
                limit: limit
            });

            console.log('Fetching ranked trips:', rankBy, order, limit);
            const url = `${API_BASE_URL}/api/trips/ranked?${params}`;
            console.log('URL:', url);

            const response = await fetch(url);

            if (!response.ok) {
                console.error('Response not OK:', response.status, response.statusText);
                return null;
            }

            const data = await response.json();
            console.log('Ranked trips received:', data);
            return data;
        } catch (error) {
            console.error('Error fetching ranked trips:', error);
            console.error('Error details:', error.message);
            return null;
        }
    },

    async getZones() {
        try {
            const response = await fetch(`${API_BASE_URL}/api/zones`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error fetching zones:', error);
            return null;
        }
    }
};

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatNumber(num) {
    return new Intl.NumberFormat('en-US').format(num);
}

function formatDistance(miles) {
    return `${miles.toFixed(2)} mi`;
}

function formatDuration(minutes) {
    if (minutes < 60) {
        return `${Math.round(minutes)} min`;
    }
    const hours = Math.floor(minutes / 60);
    const mins = Math.round(minutes % 60);
    return `${hours}h ${mins}m`;
}