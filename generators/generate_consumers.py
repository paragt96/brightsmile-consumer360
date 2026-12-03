import random
from datetime import datetime, timedelta

import pandas as pd
from faker import Faker

SEED = 42
random.seed(SEED)
Faker.seed(SEED)

OUTPUT_DIR = "data/raw"
BLANK_EMAIL_PCT = 0.05
DUPLICATE_PCT = 0.02

REGIONS = {
    "NA":   {"locale": "en_US", "country": "United States", "n": 1000},
    "EU":   {"locale": "de_DE", "country": "Germany",       "n": 1000},
    "APAC": {"locale": "en_IN", "country": "India",         "n": 1000},
}
EU_LANGUAGES = ["de", "fr", "it", "es", "nl"]


# For making 1000 rows/consumers
def make_consumer(fake, region, cfg, i):
    """Return one consumer as a dict (one CSV row)."""
    signup_dt = fake.date_between(start_date = "-3y", end_date = "today")
    modify_ts = fake.date_time_between(start_date=signup_dt,end_date="now")
    
    return{
        "consumer_id": f"{region}-{i:06d}",
        "first_name": fake.first_name(),
        "last_name" : fake.last_name(),
        "email": fake.email(),
        "phone": fake.phone_number(),
        "city": fake.city(),
        "country": cfg["country"],
        "signup_dt":signup_dt,
        "modify_ts": modify_ts,
    }


# fake = Faker("en_US")
# print(make_consumer(fake, "NA", REGIONS["NA"], 1))

#uv run python generators/generate_consumers.py

# adding blank emails in random 5% rows
def add_blank_emails(df, pct):
    """Set email to '' for pct of rows (planted data issue)."""
    idx = df.sample(frac=pct, random_state=SEED).index
    df.loc[idx, "email"] = ""
    return df

# adding duplicate emails in random 2% rows
def add_duplicate(df, pct, fake):
    """Copy pct of rows as 'updates': same consumer_id, new city, later modify_ts."""
    dups = df.sample(frac=pct, random_state = SEED).copy()
    dups["city"] = [fake.city() for _ in range(len(dups))]
    dups["modify_ts"] = dups["modify_ts"] + pd.to_timedelta([random.randint(1,30) for _ in range(len(dups))], unit="D")

    df = pd.concat([df,dups],ignore_index=True)
    return df


def main():
    for region, cfg in REGIONS.items():
        fake = Faker(cfg["locale"])

        # 1.for making n consumer
        rows = [make_consumer(fake, region, cfg, i) for i in range(1, cfg["n"]+1)]
        df = pd.DataFrame(rows)

        # 2.for EU we have some extra columns
        if region == "EU":
            df["preferred_language"] = [random.choice(EU_LANGUAGES) for _ in range(len(df))]

        # 3.for data realeted issue
        df = add_blank_emails(df, BLANK_EMAIL_PCT)
        df = add_duplicate(df, DUPLICATE_PCT, fake)

        # 4. CSV save
        df.to_csv(f"{OUTPUT_DIR}/consumer_{region.lower()}.csv", index=False)

        # 5. Print
        print(region, len(df), "rows")

if __name__ == "__main__":
    main()

# for quick validation: row_cnt_key vs key_count_check
#uv run python -c "import pandas as pd; df=pd.read_csv('data/raw/consumer_na.csv'); print(len(df), df['consumer_id'].nunique(), (df['email'].fillna('')=='').sum())"

