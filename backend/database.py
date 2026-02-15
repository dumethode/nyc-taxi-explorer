import sqlite3
import pandas as pd
import os
from datetime import datetime


class DatabaseManager:

    def __init__(self, db_path='../data/database/taxi_data.db'):
        self.db_path = db_path
        self.connection = None

    def connect(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        print(f"Connected to database: {self.db_path}")
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()
            print("Database connection closed")

    def create_schema(self, schema_file='../database_schema.sql'):
        print("Creating database schema...")

        with open(schema_file, 'r') as f:
            schema_sql = f.read()

        cursor = self.connection.cursor()
        cursor.executescript(schema_sql)
        self.connection.commit()

        print("Schema created successfully")

    def load_zones(self, zone_csv_path):
        print("Loading taxi zones into database...")

        zones_df = pd.read_csv(zone_csv_path)

        zones_df.to_sql('zones', self.connection, if_exists='replace', index=False,
                        dtype={'LocationID': 'INTEGER',
                               'Borough': 'TEXT',
                               'Zone': 'TEXT',
                               'service_zone': 'TEXT'})

        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM zones")
        count = cursor.fetchone()[0]
        print(f"Loaded {count} taxi zones")

    def load_trips(self, processed_csv_path, batch_size=10000):
        print(f"Loading trip data from {processed_csv_path}...")

        total_rows = 0

        for chunk in pd.read_csv(processed_csv_path, chunksize=batch_size):

            chunk_data = chunk[[
                'VendorID', 'tpep_pickup_datetime', 'tpep_dropoff_datetime',
                'passenger_count', 'trip_distance', 'RatecodeID', 'store_and_fwd_flag',
                'PULocationID', 'DOLocationID', 'payment_type',
                'fare_amount', 'extra', 'mta_tax', 'tip_amount', 'tolls_amount',
                'improvement_surcharge', 'total_amount', 'congestion_surcharge',
                'trip_duration_minutes', 'speed_mph', 'tip_percentage', 'cost_per_mile',
                'pickup_hour', 'pickup_date'
            ]].copy()

            chunk_data.columns = [
                'vendor_id', 'pickup_datetime', 'dropoff_datetime',
                'passenger_count', 'trip_distance', 'rate_code_id', 'store_and_fwd_flag',
                'pickup_location_id', 'dropoff_location_id', 'payment_type_id',
                'fare_amount', 'extra', 'mta_tax', 'tip_amount', 'tolls_amount',
                'improvement_surcharge', 'total_amount', 'congestion_surcharge',
                'trip_duration_minutes', 'speed_mph', 'tip_percentage', 'cost_per_mile',
                'pickup_hour', 'pickup_date'
            ]

            chunk_data.to_sql('trips', self.connection,
                              if_exists='append', index=False)

            total_rows += len(chunk_data)
            print(f"Loaded {total_rows} trips...")

        print(f"Total trips loaded: {total_rows}")

        self.connection.commit()

    def get_trips(self, filters=None, limit=100):

        query = """
            SELECT 
                t.*,
                pz.borough as pickup_borough,
                pz.zone as pickup_zone,
                dz.borough as dropoff_borough,
                dz.zone as dropoff_zone,
                pt.payment_name,
                rc.rate_name
            FROM trips t
            LEFT JOIN zones pz ON t.pickup_location_id = pz.location_id
            LEFT JOIN zones dz ON t.dropoff_location_id = dz.location_id
            LEFT JOIN payment_types pt ON t.payment_type_id = pt.payment_type_id
            LEFT JOIN rate_codes rc ON t.rate_code_id = rc.rate_code_id
            WHERE 1=1
        """

        params = []

        if filters:
            if 'min_fare' in filters:
                query += " AND t.total_amount >= ?"
                params.append(filters['min_fare'])

            if 'max_fare' in filters:
                query += " AND t.total_amount <= ?"
                params.append(filters['max_fare'])

            if 'pickup_borough' in filters:
                query += " AND pz.borough = ?"
                params.append(filters['pickup_borough'])

            if 'dropoff_borough' in filters:
                query += " AND dz.borough = ?"
                params.append(filters['dropoff_borough'])

            if 'start_date' in filters:
                query += " AND t.pickup_date >= ?"
                params.append(filters['start_date'])

            if 'end_date' in filters:
                query += " AND t.pickup_date <= ?"
                params.append(filters['end_date'])

            if 'payment_type' in filters:
                query += " AND t.payment_type_id = ?"
                params.append(filters['payment_type'])

        query += f" LIMIT {limit}"

        cursor = self.connection.cursor()
        cursor.execute(query, params)

        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_summary_statistics(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT 
                COUNT(*) as total_trips,
                SUM(total_amount) as total_revenue,
                AVG(total_amount) as avg_fare,
                AVG(trip_distance) as avg_distance,
                AVG(trip_duration_minutes) as avg_duration,
                AVG(tip_percentage) as avg_tip_percentage,
                MAX(total_amount) as max_fare,
                MIN(total_amount) as min_fare
            FROM trips
        """)

        return dict(cursor.fetchone())

    def get_hourly_statistics(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT 
                pickup_hour,
                COUNT(*) as trip_count,
                AVG(total_amount) as avg_fare,
                AVG(trip_distance) as avg_distance,
                AVG(tip_percentage) as avg_tip
            FROM trips
            GROUP BY pickup_hour
            ORDER BY pickup_hour
        """)

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_borough_statistics(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT 
                z.borough,
                COUNT(*) as trip_count,
                SUM(t.total_amount) as total_revenue,
                AVG(t.total_amount) as avg_fare,
                AVG(t.trip_distance) as avg_distance
            FROM trips t
            JOIN zones z ON t.pickup_location_id = z.location_id
            GROUP BY z.borough
            ORDER BY trip_count DESC
        """)

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_payment_statistics(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT 
                pt.payment_name,
                COUNT(*) as trip_count,
                AVG(t.total_amount) as avg_fare,
                AVG(t.tip_percentage) as avg_tip_percentage
            FROM trips t
            JOIN payment_types pt ON t.payment_type_id = pt.payment_type_id
            GROUP BY pt.payment_name
            ORDER BY trip_count DESC
        """)

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_top_routes(self, limit=10):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT 
                pz.zone as pickup_zone,
                pz.borough as pickup_borough,
                dz.zone as dropoff_zone,
                dz.borough as dropoff_borough,
                COUNT(*) as trip_count,
                AVG(t.total_amount) as avg_fare,
                AVG(t.trip_distance) as avg_distance
            FROM trips t
            JOIN zones pz ON t.pickup_location_id = pz.location_id
            JOIN zones dz ON t.dropoff_location_id = dz.location_id
            GROUP BY t.pickup_location_id, t.dropoff_location_id
            ORDER BY trip_count DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]


if __name__ == "__main__":

    db = DatabaseManager('../data/database/taxi_data.db')
    db.connect()

    db.create_schema('../database_schema.sql')

    db.load_zones('../data/raw/taxi_zone_lookup.csv')

    print("\nDatabase setup complete!")

    db.close()
