"""End to end: (generate) -> profile -> clean and load MySQL -> reports -> dashboard."""
import argparse

import m3_load_mysql as etl
from src import dashboard, generate_data, profile_data, reports
from src.common import INCREMENTAL, RAW

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="DROP and rebuild the database")
    parser.add_argument("--generate", action="store_true", help="regenerate synthetic data (overwrites data/raw)")
    parser.add_argument("--incremental", action="store_true", help="also load data/incremental/batch_*")
    args = parser.parse_args()
    if args.generate or not (RAW / "website_orders.csv").exists():
        generate_data.main()
    profile_data.main()
    etl.create_database(reset=args.reset)
    folders = [RAW] + (sorted(INCREMENTAL.glob("batch_*")) if args.incremental else [])
    for folder in folders:
        print(f"\nLoad {folder.name}:")
        print(etl.load(folder).to_string(index=False))
    reports.main()
    dashboard.main()
