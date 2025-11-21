# backend/src/app/routes_stats.py
from flask import Blueprint, request
from .data import transactions_df
from .utils import respond
import pandas as pd

bp = Blueprint("stats", __name__)


# ===============================================================
# REQ 1.3 — Average amount per city (month & year), excluding online
# ===============================================================

@bp.get("/stats/average-amount")
def average_amount():
    city = request.args.get("city")
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)

    if not (city and year and month):
        return respond({"error": "city, year, month required"}), 400

    df = transactions_df[
        (transactions_df["merchant_city"] == city)
        & (transactions_df["timestamp"].dt.year == year)
        & (transactions_df["timestamp"].dt.month == month)
        & (~transactions_df["is_online"])
    ]

    if df.empty:
        return respond({"average": None, "count": 0})

    return respond({
        "city": city,
        "year": year,
        "month": month,
        "average_amount": float(df["amount"].mean()),
        "count": int(df.shape[0]),
    })


# ===============================================================
# REQ 1.4 — Total amount per day in a state (with batch paging)
# ===============================================================

@bp.get("/stats/total-amount-by-day")
def total_by_day():
    state = request.args.get("state")
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    batch = request.args.get("batch", type=int)
    page = request.args.get("page", type=int, default=1)

    if not (state and year and month and batch):
        return respond({"error": "state, year, month, batch required"}), 400

    df = transactions_df[
        (transactions_df["merchant_state"] == state)
        & (transactions_df["timestamp"].dt.year == year)
        & (transactions_df["timestamp"].dt.month == month)
    ]

    # group per day
    df = df.copy()
    df["day"] = df["timestamp"].dt.day
    grouped = df.groupby("day")["amount"].sum().reset_index()

    start = (page - 1) * batch
    end = start + batch
    result = grouped.iloc[start:end].to_dict(orient="records")

    return respond({
        "state": state,
        "year": year,
        "month": month,
        "batch": batch,
        "page": page,
        "data": result,
    })


# ===============================================================
# REQ 1.5 — Top/bottom N transactions
# ===============================================================

@bp.get("/stats/extreme-transactions")
def extreme_transactions():
    mode = request.args.get("mode")  # "top" or "bottom"
    N = request.args.get("N", type=int)
    year = request.args.get("year", type=int)
    prev_years = request.args.get("prev_years", type=int)

    if not (mode and N and year):
        return respond({"error": "mode, N, year required"}), 400

    if prev_years:
        years = list(range(year - prev_years, year + 1))
        df = transactions_df[transactions_df["timestamp"].dt.year.isin(years)]
    else:
        df = transactions_df[transactions_df["timestamp"].dt.year == year]

    if df.empty:
        return respond([])

    df_sorted = df.sort_values("amount", ascending=(mode == "bottom"))
    topN = df_sorted.head(N).reset_index()

    records = topN.to_dict(orient="records")
    for r in records:
        r["timestamp"] = r["timestamp"].isoformat()

    return respond(records)
