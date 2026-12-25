import pandas as pd
import os

files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for file in files:
    print("\n" + "=" * 60)
    print("FILE:", file)

    if os.path.exists(file):
        df = pd.read_csv(file)

        print("Rows and columns:", df.shape)
        print("Column names:", list(df.columns))
        print("\nFirst 3 rows:")
        print(df.head(3).to_string(index=False))
    else:
        print("FILE NOT FOUND!")

print("\nDataset inspection completed.")
