import pandas as pd

df = pd.read_csv("orders.csv")
raw = df["created_at"].astype(str).str.strip()
utc = raw.str.contains(r"(?:Z|\+00:00)$")
ts = pd.to_datetime(raw.str.replace(r"(?:Z|\+00:00)$", "", regex=True), format="mixed")
df["created_ist"] = ts.mask(utc, ts + pd.Timedelta(hours=5, minutes=30))
stores = pd.read_csv("stores.csv")
df["city"] = df["store_id"].map(stores.set_index("store_id")["city"])

ref = df[df["gmv"] < 0].drop_duplicates("order_id")
orders = df[df["gmv"] >= 0].drop_duplicates("order_id")
test = orders["is_test"].astype(str).str.lower().isin(["true", "1"])
delivered = orders["status"].str.strip().str.upper() == "DELIVERED"
orders = orders[~test & delivered].copy()
refund = -ref.set_index(ref["order_id"].str.removesuffix("-R"))["gmv"]
orders["refund_gmv"] = orders["order_id"].map(refund).fillna(0)
orders.to_csv("orders_clean.csv", index=False)
