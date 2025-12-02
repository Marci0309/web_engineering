# backend/src/app/routes_transactions.py
from flask import Blueprint, request
from . import data
from .utils import respond
import pandas as pd
from pandas.api.types import is_datetime64_any_dtype as is_datetime

bp = Blueprint("transactions", __name__)


@bp.get("/transactions/<int:tx_id>")
def get_transaction(tx_id):
    df = data.transactions_df

    if df is None or tx_id not in df.index:
        return respond({"error": "Transaction not found", "id": tx_id}), 404

    # work on a copy so we can safely tweak the timestamp
    row = df.loc[tx_id].copy()

    # ensure timestamp is datetimelike
    ts = pd.to_datetime(row["timestamp"], errors="coerce")

    out = row.to_dict()
    out["id"] = int(tx_id)

    if ts is not None and not pd.isna(ts):
        # proper datetime → ISO string
        out["timestamp"] = ts.isoformat()
    else:
        # fallback: either None or the original value as string
        val = row["timestamp"]
        out["timestamp"] = None if val is None else str(val)

    return respond(out)


@bp.post("/transactions")
def create_transaction():
    body = request.get_json() or {}

    required = [
        "timestamp", "client_id", "card_id", "amount", "use_chip",
        "merchant_id", "merchant_city", "merchant_state", "zip",
        "mcc", "is_online",
    ]
    missing = [f for f in required if f not in body]
    if missing:
        return respond({"error": "Missing fields", "fields": missing}), 400

    try:
        ts = pd.to_datetime(body["timestamp"])
    except Exception:
        return respond({"error": "Invalid timestamp format"}), 400

    df = data.transactions_df
    new_id = int(df.index.max()) + 1 if len(df) > 0 else 1

    row = {
        "timestamp": ts,
        "client_id": int(body["client_id"]),
        "card_id": int(body["card_id"]),
        "amount": float(body["amount"]),
        "use_chip": body["use_chip"],
        "merchant_id": int(body["merchant_id"]),
        "merchant_city": body["merchant_city"],
        "merchant_state": body["merchant_state"],
        "zip": str(body["zip"]),
        "mcc": int(body["mcc"]),
        "is_online": bool(body["is_online"]),
    }

    data.transactions_df.loc[new_id] = row
    data.save_transactions()

    out = row.copy()
    out["id"] = new_id
    out["timestamp"] = ts.isoformat()
    return respond(out), 201


@bp.put("/transactions/<int:tx_id>")
def update_transaction(tx_id):
    if tx_id not in data.transactions_df.index:
        return respond({"error": "Transaction not found"}), 404

    row = data.transactions_df.loc[tx_id].copy()
    body = request.get_json() or {}

    def maybe(field, cast=None):
        if field in body:
            row[field] = cast(body[field]) if cast else body[field]

    try:
        maybe("timestamp", pd.to_datetime)
    except Exception:
        return respond({"error": "Invalid timestamp format"}), 400

    maybe("client_id", int)
    maybe("card_id", int)
    maybe("amount", float)
    maybe("use_chip")
    maybe("merchant_id", int)
    maybe("merchant_city")
    maybe("merchant_state")
    maybe("zip", str)
    maybe("mcc", int)
    maybe("is_online", bool)

    data.transactions_df.loc[tx_id] = row
    data.save_transactions()

    out = row.to_dict()
    out["id"] = tx_id
    out["timestamp"] = row["timestamp"].isoformat()
    return respond(out)


@bp.delete("/transactions/<int:tx_id>")
def delete_transaction(tx_id):
    if tx_id not in data.transactions_df.index:
        return respond({"error": "Transaction not found"}), 404

    data.transactions_df.drop(index=tx_id, inplace=True)
    data.save_transactions()

    return respond({"deleted_id": tx_id})


def _ensure_timestamp_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure df['timestamp'] is datetime before using .dt."""
    if not df.empty and not is_datetime(df["timestamp"]):
        df = df.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df


@bp.get("/clients/<int:client_id>/transactions")
def get_client_transactions(client_id):
    # work on a copy so we don't accidentally mutate the global df
    df = data.transactions_df[data.transactions_df["client_id"] == client_id].copy()

    # make absolutely sure timestamp is datetime here
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)

    if year:
        df = df[df["timestamp"].dt.year == year]
    if month:
        df = df[df["timestamp"].dt.month == month]

    records = df.reset_index().to_dict(orient="records")
    for r in records:
        r["timestamp"] = r["timestamp"].isoformat()
    return respond(records)



@bp.delete("/clients/<int:client_id>/transactions")
def delete_client_transactions(client_id):
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)

    if not (year and month):
        return respond({"error": "year and month required"}), 400

    # work on a copy, enforce datetime
    df = data.transactions_df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    mask = (
        (df["client_id"] == client_id)
        & (df["timestamp"].dt.year == year)
        & (df["timestamp"].dt.month == month)
    )

    to_delete = df[mask]
    count = int(to_delete.shape[0])

    data.transactions_df.drop(index=to_delete.index, inplace=True)
    data.save_transactions()

    return respond({
        "client_id": client_id,
        "year": year,
        "month": month,
        "deleted": count,
    })
