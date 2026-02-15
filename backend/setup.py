from database import DatabaseManager
from data_processor import TaxiDataProcessor
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def main():
    print("=" * 80)
    print("NYC TAXI DATA EXPLORER - SETUP SCRIPT")
    print("=" * 80)
    print()

    raw_data = input(
        "Enter path to raw trip data file (parquet or csv): ").strip()
    if not os.path.exists(raw_data):
        print(f"Error: File not found: {raw_data}")
        return

    zone_lookup = input("Enter path to zone lookup CSV: ").strip()
    if not os.path.exists(zone_lookup):
        print(f"Error: File not found: {zone_lookup}")
        return

    print("\nStarting data processing...")
    print()

    output_csv = "../data/processed/cleaned_taxi_data.csv"
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)

    processor = TaxiDataProcessor(raw_data, zone_lookup)
    processor.process_all(output_csv)

    print("\n" + "=" * 80)
    print("DATA PROCESSING COMPLETE")
    print("=" * 80)
    print()

    print("Now setting up database...")
    print()

    db = DatabaseManager('../data/database/taxi_data.db')
    db.connect()

    print("Creating database schema...")
    db.create_schema('../database_schema.sql')

    print("Loading taxi zones...")
    db.load_zones(zone_lookup)

    print("Loading trip data (this may take a few minutes)...")
    db.load_trips(output_csv)

    print("\nRunning sample queries...")
    stats = db.get_summary_statistics()
    print(f"\nDatabase Statistics:")
    print(f"  Total trips: {stats['total_trips']:,}")
    print(f"  Total revenue: ${stats['total_revenue']:,.2f}")
    print(f"  Average fare: ${stats['avg_fare']:.2f}")
    print(f"  Average distance: {stats['avg_distance']:.2f} miles")

    db.close()

    print("\n" + "=" * 80)
    print("SETUP COMPLETE!")
    print("=" * 80)
    print("\nYou can now start the Flask API server by running:")
    print("  python app.py")
    print()
    print("Then open frontend/index.html in your browser")
    print("=" * 80)


if __name__ == "__main__":
    main()
