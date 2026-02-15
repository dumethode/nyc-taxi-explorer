import pandas as pd
import os
from datetime import datetime


class TaxiDataProcessor:

    def __init__(self, raw_data_path, zone_lookup_path):
        self.raw_data_path = raw_data_path
        self.zone_lookup_path = zone_lookup_path
        self.data = None
        self.zone_lookup = None
        self.data_quality_log = []

    def log_issue(self, issue):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data_quality_log.append(f"[{timestamp}] {issue}")
        print(f"DATA QUALITY: {issue}")

    def load_raw_data(self):
        print("Loading raw trip data...")

        if self.raw_data_path.endswith('.parquet'):
            self.data = pd.read_parquet(self.raw_data_path)
            self.log_issue(
                f"Loaded {len(self.data)} records from parquet file")
        elif self.raw_data_path.endswith('.csv'):
            self.data = pd.read_csv(self.raw_data_path)
            self.log_issue(f"Loaded {len(self.data)} records from CSV file")
        else:
            raise ValueError("File must be .parquet or .csv format")

        print(f"Original data shape: {self.data.shape}")

        self.zone_lookup = pd.read_csv(self.zone_lookup_path)
        print(f"Loaded {len(self.zone_lookup)} taxi zones")

        return True

    def clean_missing_values(self):
        print("\nCleaning missing values...")

        initial_rows = len(self.data)

        for column in self.data.columns:
            missing_count = self.data[column].isnull().sum()
            if missing_count > 0:
                self.log_issue(
                    f"Column '{column}' has {missing_count} missing values ({missing_count/len(self.data)*100:.2f}%)")

        self.data = self.data.dropna(subset=['tpep_pickup_datetime', 'tpep_dropoff_datetime',
                                             'trip_distance', 'fare_amount', 'total_amount'])

        removed_rows = initial_rows - len(self.data)
        if removed_rows > 0:
            self.log_issue(
                f"Removed {removed_rows} rows with critical missing values")

        self.data['passenger_count'] = self.data['passenger_count'].fillna(1)

        return True

    def remove_outliers(self):
        print("\nRemoving outliers and invalid data...")

        initial_rows = len(self.data)

        self.data = self.data[self.data['fare_amount'] >= 0]
        self.data = self.data[self.data['trip_distance'] > 0]
        self.data = self.data[self.data['trip_distance'] < 100]
        self.data = self.data[self.data['passenger_count'] > 0]
        self.data = self.data[self.data['passenger_count'] <= 6]
        self.data = self.data[self.data['total_amount'] > 0]
        self.data = self.data[self.data['total_amount'] < 500]

        self.data['tpep_pickup_datetime'] = pd.to_datetime(
            self.data['tpep_pickup_datetime'], errors='coerce')
        self.data['tpep_dropoff_datetime'] = pd.to_datetime(
            self.data['tpep_dropoff_datetime'], errors='coerce')

        self.data = self.data.dropna(
            subset=['tpep_pickup_datetime', 'tpep_dropoff_datetime'])

        self.data = self.data[self.data['tpep_pickup_datetime']
                              < self.data['tpep_dropoff_datetime']]

        trip_duration = (self.data['tpep_dropoff_datetime'] -
                         self.data['tpep_pickup_datetime']).dt.total_seconds()
        self.data = self.data[trip_duration > 60]
        self.data = self.data[trip_duration < 86400]

        removed_rows = initial_rows - len(self.data)
        self.log_issue(
            f"Removed {removed_rows} outlier records ({removed_rows/initial_rows*100:.2f}%)")

        return True

    def remove_duplicates(self):
        print("\nChecking for duplicates...")

        initial_rows = len(self.data)

        self.data = self.data.drop_duplicates()

        removed_rows = initial_rows - len(self.data)
        if removed_rows > 0:
            self.log_issue(f"Removed {removed_rows} duplicate records")

        return True

    def create_derived_features(self):
        print("\nCreating derived features...")

        self.data['trip_duration_minutes'] = (
            self.data['tpep_dropoff_datetime'] -
            self.data['tpep_pickup_datetime']
        ).dt.total_seconds() / 60

        self.data['speed_mph'] = self.data['trip_distance'] / \
            (self.data['trip_duration_minutes'] / 60)
        self.data['speed_mph'] = self.data['speed_mph'].round(2)

        self.data['tip_percentage'] = (
            (self.data['tip_amount'] / self.data['fare_amount']) * 100
        ).round(2)
        self.data.loc[self.data['fare_amount'] == 0, 'tip_percentage'] = 0

        self.data['cost_per_mile'] = (
            self.data['total_amount'] / self.data['trip_distance']
        ).round(2)
        self.data.loc[self.data['trip_distance'] == 0, 'cost_per_mile'] = 0

        self.data['pickup_hour'] = self.data['tpep_pickup_datetime'].dt.hour
        self.data['pickup_day_of_week'] = self.data['tpep_pickup_datetime'].dt.dayofweek
        self.data['pickup_date'] = self.data['tpep_pickup_datetime'].dt.date

        self.data['is_weekend'] = self.data['pickup_day_of_week'].isin([
                                                                       5, 6]).astype(int)

        print("Created derived features:")
        print("  1. trip_duration_minutes - How long each trip took")
        print("  2. speed_mph - Average speed during the trip")
        print("  3. tip_percentage - Tip as percentage of fare")
        print("  4. cost_per_mile - Cost per mile traveled")
        print("  5. pickup_hour - Hour of day for pickup")
        print("  6. is_weekend - Whether trip was on weekend")

        return True

    def merge_zone_data(self):
        print("\nMerging zone lookup data...")

        self.data = self.data.merge(
            self.zone_lookup[['LocationID', 'Borough', 'Zone']],
            left_on='PULocationID',
            right_on='LocationID',
            how='left'
        )

        self.data.rename(columns={
            'Borough': 'pickup_borough',
            'Zone': 'pickup_zone'
        }, inplace=True)

        self.data.drop('LocationID', axis=1, inplace=True)

        self.data = self.data.merge(
            self.zone_lookup[['LocationID', 'Borough', 'Zone']],
            left_on='DOLocationID',
            right_on='LocationID',
            how='left'
        )

        self.data.rename(columns={
            'Borough': 'dropoff_borough',
            'Zone': 'dropoff_zone'
        }, inplace=True)

        self.data.drop('LocationID', axis=1, inplace=True)

        unknown_pickup = self.data['pickup_borough'].isnull().sum()
        unknown_dropoff = self.data['dropoff_borough'].isnull().sum()

        if unknown_pickup > 0:
            self.log_issue(
                f"{unknown_pickup} trips have unknown pickup locations")
        if unknown_dropoff > 0:
            self.log_issue(
                f"{unknown_dropoff} trips have unknown dropoff locations")

        return True

    def normalize_data(self):
        print("\nNormalizing data types...")

        self.data['VendorID'] = self.data['VendorID'].astype(int)
        self.data['passenger_count'] = self.data['passenger_count'].astype(int)
        self.data['RatecodeID'] = self.data['RatecodeID'].astype(int)
        self.data['payment_type'] = self.data['payment_type'].astype(int)
        self.data['PULocationID'] = self.data['PULocationID'].astype(int)
        self.data['DOLocationID'] = self.data['DOLocationID'].astype(int)

        numeric_columns = ['trip_distance', 'fare_amount', 'extra', 'mta_tax',
                           'tip_amount', 'tolls_amount', 'total_amount']
        for col in numeric_columns:
            if col in self.data.columns:
                self.data[col] = self.data[col].round(2)

        return True

    def save_processed_data(self, output_path):
        print(f"\nSaving processed data to {output_path}...")

        self.data.to_csv(output_path, index=False)
        print(f"Saved {len(self.data)} cleaned records")

        log_path = output_path.replace('.csv', '_quality_log.txt')
        with open(log_path, 'w') as f:
            f.write("DATA QUALITY LOG\n")
            f.write("=" * 80 + "\n\n")
            for entry in self.data_quality_log:
                f.write(entry + "\n")

        print(f"Data quality log saved to {log_path}")

        return True

    def process_all(self, output_path):
        print("=" * 80)
        print("NYC TAXI DATA PROCESSING PIPELINE")
        print("=" * 80)

        self.load_raw_data()
        self.clean_missing_values()
        self.remove_outliers()
        self.remove_duplicates()
        self.create_derived_features()
        self.merge_zone_data()
        self.normalize_data()
        self.save_processed_data(output_path)

        print("\n" + "=" * 80)
        print("PROCESSING COMPLETE")
        print("=" * 80)
        print(f"Final dataset: {len(self.data)} records")
        print(f"Original columns: {self.data.shape[1]}")
        print(f"Data quality issues logged: {len(self.data_quality_log)}")

        return self.data


if __name__ == "__main__":

    raw_data = "../data/raw/yellow_tripdata_2019-01.parquet"
    zone_lookup = "../data/raw/taxi_zone_lookup.csv"
    output = "../data/processed/cleaned_taxi_data.csv"

    processor = TaxiDataProcessor(raw_data, zone_lookup)
    processed_data = processor.process_all(output)

    print("\nSample of processed data:")
    print(processed_data.head())

    print("\nData summary:")
    print(processed_data.describe())
