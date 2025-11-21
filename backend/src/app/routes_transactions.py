# backend/src/app/routes_transactions.py
from flask import Blueprint, request
from .data import transactions_df, save_transactions
from .utils import respond
import pandas as pd

bp = Blueprint("transactions", __name__)


@bp.get("/transactions/<int:tx_id>")
def get_transaction(tx_id):
    if tx_id not in transactions_df.index:
        return respond({"error": "Transaction not found"}), 404

    row = transactions_df.loc[tx_id]
    data = row.to_dict()
    data["id"] = tx_id
    data["timestamp"] = row["timestamp"].isoformat()
    return respond(data)


@bp.post("/transactions")
def create_transaction():
    data = request.get_json() or {}

    required = [
        "timestamp", "client_id", "card_id", "amount", "use_chip",
        "merchant_id", "merchant_city", "merchant_state", "zip",
        "mcc", "is_online",
    ]
    missing = [f for f in required if f not in data]
    if missing:
        return respond({"error": "Missing fields", "fields": missing}), 400

    try:
        ts = pd.to_datetime(data["timestamp"])
    except Exception:
        return respond({"error": "Invalid timestamp format"}), 400

    new_id = int(transactions_df.index.max()) + 1

    row = {
        "timestamp": ts,
        "client_id": int(data["client_id"]),
        "card_id": int(data["card_id"]),
        "amount": float(data["amount"]),
        "use_chip": data["use_chip"],
        "merchant_id": int(data["merchant_id"]),
        "merchant_city": data["merchant_city"],
        "merchant_state": data["merchant_state"],
        "zip": str(data["zip"]),
        "mcc": int(data["mcc"]),
        "is_online": bool(data["is_online"]),
    }

    transactions_df.loc[new_id] = row
    save_transactions()

    out = row.copy()
    out["id"] = new_id
    out["timestamp"] = ts.isoformat()
    return respond(out), 201


@bp.put("/transactions/<int:tx_id>")
def update_transaction(tx_id):
    if tx_id not in transactions_df.index:
        return respond({"error": "Transaction not found"}), 404

    row = transactions_df.loc[tx_id].copy()
    data = request.get_json() or {}

    def maybe(field, cast=None):
        if field in data:
            row[field] = cast(data[field]) if cast else data[field]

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

    transactions_df.loc[tx_id] = row
    save_transactions()

    out = row.to_dict()
    out["id"] = tx_id
    out["timestamp"] = row["timestamp"].isoformat()
    return respond(out)


@bp.delete("/transactions/<int:tx_id>")
def delete_transaction(tx_id):
    if tx_id not in transactions_df.index:
        return respond({"error": "Transaction not found"}), 404

    transactions_df.drop(index=tx_id, inplace=True)
    save_transactions()

    return respond({"deleted_id": tx_id})


@bp.get("/clients/<int:client_id>/transactions")
def get_client_transactions(client_id):
    df = transactions_df[transactions_df["client_id"] == client_id]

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

    mask = (
        (transactions_df["client_id"] == client_id)
        & (transactions_df["timestamp"].dt.year == year)
        & (transactions_df["timestamp"].dt.month == month)
    )

    to_delete = transactions_df[mask]
    count = int(to_delete.shape[0])

    transactions_df.drop(index=to_delete.index, inplace=True)
    save_transactions()

    return respond({
        "client_id": client_id,
        "year": year,
        "month": month,
        "deleted": count,
    })
