import os
import random
from datetime import date, datetime, timedelta

import pandas as pd

# ---------- Config ----------
SEED = 42
RAW_DIR = "data/raw"
SALES_DIR = os.path.join(RAW_DIR, "sales")
START_DATE = date(2026, 11, 1)
NUM_DAYS = 30
ORDERS_PER_DAY = 150
MAX_LINES_PER_ORDER = 4
LATE_PCT = 0.01  # 1% of rows arrive 3-7 days late


def load_consumers():
    files = [f for f in os.listdir(RAW_DIR) if f.startswith("consumer_") and f.endswith(".csv")]
    df = pd.concat([pd.read_csv(os.path.join(RAW_DIR, f)) for f in files])
    return df["consumer_id"].drop_duplicates().tolist()


def load_products():
    df = pd.read_csv(os.path.join(RAW_DIR, "products.csv"))
    return df[["product_id", "unit_price"]].to_dict("records")


def make_orders_for_day(day, consumers, products, order_counter):
    rows = []
    for _ in range(ORDERS_PER_DAY):
        order_counter += 1
        order_id = f"ORD-{order_counter:07d}"
        consumer_id = random.choice(consumers)
        order_ts = datetime.combine(day, datetime.min.time()) + timedelta(
            seconds=random.randint(0, 86399)
        )
        for line_number in range(1, random.randint(1, MAX_LINES_PER_ORDER) + 1):
            product = random.choice(products)
            qty = random.randint(1, 5)
            rows.append({
                "order_id": order_id,
                "line_number": line_number,          # composite key: order_id + line_number
                "consumer_id": consumer_id,
                "product_id": product["product_id"],
                "quantity": qty,
                "unit_price": product["unit_price"],
                "line_amount": round(qty * product["unit_price"], 2),
                "order_ts": order_ts,
                "modify_ts": order_ts,
                "file_dt": day,                      # which daily file it lands in
            })
    return rows, order_counter


def add_late_arrivals(df, pct):
    late_idx = df.sample(frac=pct, random_state=SEED + 2).index
    df.loc[late_idx, "file_dt"] = df.loc[late_idx, "file_dt"].apply(
        lambda d: d + timedelta(days=random.randint(3, 7))
    )
    return df, len(late_idx)


def main():
    random.seed(SEED)
    os.makedirs(SALES_DIR, exist_ok=True)

    consumers = load_consumers()
    products = load_products()

    all_rows, order_counter = [], 0
    for i in range(NUM_DAYS):
        day = START_DATE + timedelta(days=i)
        rows, order_counter = make_orders_for_day(day, consumers, products, order_counter)
        all_rows.extend(rows)

    df = pd.DataFrame(all_rows)
    df, late_count = add_late_arrivals(df, LATE_PCT)

    for file_dt, part in df.groupby("file_dt"):
        out = os.path.join(SALES_DIR, f"sales_{file_dt:%Y%m%d}.csv")
        part.drop(columns="file_dt").to_csv(out, index=False)

    print(f"orders={order_counter} rows={len(df)} late_rows={late_count} files={df['file_dt'].nunique()}")


if __name__ == "__main__":
    main()