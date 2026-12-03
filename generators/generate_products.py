import random
from datetime import datetime
import pandas as pd
from faker import Faker

SEED = 42
random.seed(SEED)
Faker.seed(SEED)
fake = Faker("en_US")

OUTPUT_FILE = "data/raw/product.csv"
N_PRODUCTS = 50

CATEGORIES = {
    "Oral Care": ["Toothpaste","Toothbrush","MouthWave","Dental Floss"],
    "Skin Care": ["Face Wash", "Moisturizer", "Sunscreen","Body Lotion"]
}

BRANDS = ["BrightSmile","GlowCare","Facewave", "PureLeaf"]
ADJECTIVES = ["Fresh Mint", "Ultra White", "Herbal", "Sensitive", "Daily Glow", "Charcoal"]

def messy_case(text):
    """Randomly change case to plant a data issue, e.g. 'FRESH mint Toothpaste'."""
    return " ".join(random.choice([w.upper(), w.lower(), w]) for w in text.split())

def make_product(i):
    """Return one product as a dict"""
    category = random.choice(list(CATEGORIES))
    ptype = random.choice(CATEGORIES[category])
    name = messy_case(f"{random.choice(ADJECTIVES)} {ptype}")

    return{
        "product_id": f"P{i:03d}",
        "product_name": name,
        "category": category,
        "brand":random.choice(BRANDS),
        "unit_price": round(random.uniform(1,25), 2),
        "modify_ts": fake.date_time_between(start_date="-1y", end_date="now"),
    }

def main():
    rows = [make_product(i) for i in range(1, N_PRODUCTS +1)]
    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_FILE, index = False)
    print("products", len(df),"rows")


if __name__ == "__main__":
    main()


# git add generators/generate_products.py
# git commit -m "add product master generator with mixed-case names"
# git push -u origin feature/day1-generators