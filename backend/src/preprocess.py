import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "db" / "transactions_data.csv"
CLEAN = BASE / "db" / "transactions_clean.csv"


def clean_amount(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )


def preprocess_transactions(chunksize=100_000):
    first = True

    for chunk in pd.read_csv(RAW, chunksize=chunksize):

        # ----------------------------------------------------
        # 1. Drop rows with errors
        # ----------------------------------------------------
        chunk["errors"] = chunk["errors"].astype(str)
        mask = chunk["errors"].str.strip().isin(["", "nan"])
        chunk = chunk[mask]

        # ----------------------------------------------------
        # 2. Convert datatypes
        # ----------------------------------------------------
        chunk["id"] = chunk["id"].astype(int)
        chunk["client_id"] = chunk["client_id"].astype(int)
        chunk["card_id"] = chunk["card_id"].astype(int)
        chunk["merchant_id"] = chunk["merchant_id"].astype(int)
        chunk["mcc"] = chunk["mcc"].astype(int)

        # US zip codes can start with zero, so keep as string
        chunk["zip"] = chunk["zip"].astype(str).str.replace(".0", "", regex=False)

        # Clean the amount column
        chunk["amount"] = clean_amount(chunk["amount"])

        # Date → datetime
        chunk["timestamp"] = pd.to_datetime(chunk["date"])

        # ----------------------------------------------------
        # 3. Derived values
        # ----------------------------------------------------
        chunk["is_online"] = (chunk["merchant_city"] == "ONLINE") | (
            chunk["merchant_state"] == "ONLINE"
        )

        # ----------------------------------------------------
        # 4. Keep only needed columns
        # ----------------------------------------------------
        keep = [
            "id",
            "timestamp",
            "client_id",
            "card_id",
            "amount",
            "use_chip",
            "merchant_id",
            "merchant_city",
            "merchant_state",
            "zip",
            "mcc",
            "is_online",
        ]

        chunk = chunk[keep]

        # ----------------------------------------------------
        # 5. Save to cleaned CSV
        # ----------------------------------------------------
        chunk.to_csv(
            CLEAN,
            index=False,
            mode="w" if first else "a",
            header=first,
        )

        first = False


if __name__ == "__main__":
    preprocess_transactions()
