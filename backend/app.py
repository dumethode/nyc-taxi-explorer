from flask import Flask, jsonify, request
from flask_cors import CORS
from database import DatabaseManager
from custom_algorithm import TripRanker
import json

app = Flask(__name__)
CORS(app)

db = DatabaseManager('../data/database/taxi_data.db')
ranker = TripRanker()


@app.route('/')
def home():
    return jsonify({
        'message': 'NYC Taxi Data Explorer API',
        'version': '1.0',
        'endpoints': {
            '/api/trips': 'Get filtered trip data',
            '/api/stats': 'Get summary statistics',
            '/api/stats/hourly': 'Get hourly statistics',
            '/api/stats/borough': 'Get borough statistics',
            '/api/stats/payment': 'Get payment statistics',
            '/api/routes/top': 'Get top routes',
            '/api/zones': 'Get all zones',
            '/api/trips/ranked': 'Get ranked trips using custom algorithm'
        }
    })


@app.route('/api/trips', methods=['GET'])
def get_trips():

    try:
        filters = {}

        min_fare = request.args.get('min_fare')
        if min_fare:
            filters['min_fare'] = float(min_fare)

        max_fare = request.args.get('max_fare')
        if max_fare:
            filters['max_fare'] = float(max_fare)

        pickup_borough = request.args.get('pickup_borough')
        if pickup_borough:
            filters['pickup_borough'] = pickup_borough

        dropoff_borough = request.args.get('dropoff_borough')
        if dropoff_borough:
            filters['dropoff_borough'] = dropoff_borough

        start_date = request.args.get('start_date')
        if start_date:
            filters['start_date'] = start_date

        end_date = request.args.get('end_date')
        if end_date:
            filters['end_date'] = end_date

        payment_type = request.args.get('payment_type')
        if payment_type:
            filters['payment_type'] = int(payment_type)

        limit = int(request.args.get('limit', 100))

        db.connect()
        trips = db.get_trips(filters=filters, limit=limit)
        db.close()

        return jsonify({
            'success': True,
            'count': len(trips),
            'trips': trips
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/trips/ranked', methods=['GET'])
def get_ranked_trips():

    try:
        rank_by = request.args.get('rank_by', 'fare')
        limit = int(request.args.get('limit', 20))
        order = request.args.get('order', 'desc')

        ascending = order == 'asc'

        db.connect()
        trips = db.get_trips(limit=1000)
        db.close()

        if rank_by == 'fare':
            ranked_trips = ranker.rank_by_fare(
                trips, limit=limit, ascending=ascending)
        elif rank_by == 'distance':
            ranked_trips = ranker.rank_by_distance(
                trips, limit=limit, ascending=ascending)
        elif rank_by == 'duration':
            ranked_trips = ranker.rank_by_duration(
                trips, limit=limit, ascending=ascending)
        elif rank_by == 'tip':
            ranked_trips = ranker.rank_by_tip_percentage(
                trips, limit=limit, ascending=ascending)
        else:
            return jsonify({
                'success': False,
                'error': 'Invalid rank_by parameter. Use: fare, distance, duration, or tip'
            }), 400

        stats = ranker.sorter.get_statistics()

        return jsonify({
            'success': True,
            'count': len(ranked_trips),
            'rank_by': rank_by,
            'order': order,
            'algorithm_stats': stats,
            'trips': ranked_trips
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():

    try:
        db.connect()
        stats = db.get_summary_statistics()
        db.close()

        return jsonify({
            'success': True,
            'statistics': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats/hourly', methods=['GET'])
def get_hourly_stats():

    try:
        db.connect()
        stats = db.get_hourly_statistics()
        db.close()

        return jsonify({
            'success': True,
            'count': len(stats),
            'statistics': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats/borough', methods=['GET'])
def get_borough_stats():

    try:
        db.connect()
        stats = db.get_borough_statistics()
        db.close()

        return jsonify({
            'success': True,
            'count': len(stats),
            'statistics': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats/payment', methods=['GET'])
def get_payment_stats():

    try:
        db.connect()
        stats = db.get_payment_statistics()
        db.close()

        return jsonify({
            'success': True,
            'count': len(stats),
            'statistics': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/routes/top', methods=['GET'])
def get_top_routes():

    try:
        limit = int(request.args.get('limit', 10))

        db.connect()
        routes = db.get_top_routes(limit=limit)
        db.close()

        return jsonify({
            'success': True,
            'count': len(routes),
            'routes': routes
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/zones', methods=['GET'])
def get_zones():

    try:
        db.connect()
        cursor = db.connection.cursor()
        cursor.execute("SELECT * FROM zones")
        zones = [dict(row) for row in cursor.fetchall()]
        db.close()

        return jsonify({
            'success': True,
            'count': len(zones),
            'zones': zones
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("=" * 80)
    print("NYC TAXI DATA EXPLORER API")
    print("=" * 80)
    print("Starting Flask server...")
    print("API will be available at: http://localhost:5000")
    print("\nAvailable endpoints:")
    print("  GET  /api/trips")
    print("  GET  /api/trips/ranked")
    print("  GET  /api/stats")
    print("  GET  /api/stats/hourly")
    print("  GET  /api/stats/borough")
    print("  GET  /api/stats/payment")
    print("  GET  /api/routes/top")
    print("  GET  /api/zones")
    print("=" * 80)

    app.run(debug=True, host='0.0.0.0', port=5000)
