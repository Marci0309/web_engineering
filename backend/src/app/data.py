# backend/src/app/data.py
from pathlib import Path
import pandas as pd

# backend/src/app/data.py
BACKEND_DIR = Path(__file__).resolve().parents[2]
DB_DIR = BACKEND_DIR / "db"

RAW_TX_PATH = DB_DIR / "transactions_data.csv"
CLEAN_TX_PATH = DB_DIR / "transactions_clean.csv"

transactions_df: pd.DataFrame | None = None


def _clean_amount(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )


def preprocess_transactions(chunksize=100_000):
    """Clean raw CSV into a consistent cleaned CSV once."""
    first = True

    for chunk in pd.read_csv(RAW_TX_PATH, chunksize=chunksize):
        chunk["errors"] = chunk["errors"].astype(str)
        mask_ok = chunk["errors"].str.strip().isin(["", "nan"])
        chunk = chunk[mask_ok]

        chunk["id"] = chunk["id"].astype(int)
        chunk["client_id"] = chunk["client_id"].astype(int)
        chunk["card_id"] = chunk["card_id"].astype(int)
        chunk["merchant_id"] = chunk["merchant_id"].astype(int)
        chunk["mcc"] = chunk["mcc"].astype(int)
        chunk["zip"] = chunk["zip"].astype(str).str.replace(".0", "", regex=False)

        chunk["amount"] = _clean_amount(chunk["amount"])

        # convert timestamp
        chunk["timestamp"] = pd.to_datetime(chunk["date"])

        chunk["is_online"] = (chunk["merchant_city"] == "ONLINE") | (
            chunk["merchant_state"] == "ONLINE"
        )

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

        chunk.to_csv(
            CLEAN_TX_PATH,
            index=False,
            mode="w" if first else "a",
            header=first,
        )
        first = False


def load_transactions():
    """Load cleaned transactions and ensure timestamp is datetime."""
    global transactions_df
    df = pd.read_csv(
        CLEAN_TX_PATH,
        parse_dates=["timestamp"],  # ensures correct dtype
    )
    df.set_index("id", inplace=True)
    transactions_df = df


def save_transactions():
    """Save the global transactions dataframe back to CSV."""
    global transactions_df
    df_to_save = transactions_df.reset_index()
    df_to_save.to_csv(
        CLEAN_TX_PATH,
        index=False,
        date_format="%Y-%m-%dT%H:%M:%S",  # consistent, clean ISO
    )
