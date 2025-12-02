# backend/src/app/routes_stats.py
from flask import Blueprint, request
from . import data
from .utils import respond
import pandas as pd

bp = Blueprint("stats", __name__)


# ===============================================================
# Helper: always return a safe dataframe
# ===============================================================
def _df_with_datetime() -> pd.DataFrame:
    df = data.transactions_df.copy()

    # Ensure timestamp is datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # Ensure is_online is boolean (no warnings)
    if "is_online" in df.columns:
    # Convert everything to string first → no downcasting risk
        df["is_online"] = (
            df["is_online"]
            .astype(str)            # force consistent dtype
            .replace({"nan": "False", "None": "False"})
            .map(lambda x: x.lower() == "true")  # convert to bool safely
    )

    return df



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

    df = _df_with_datetime()

    df = df[
        (df["merchant_city"] == city)
        & (df["timestamp"].dt.year == year)
        & (df["timestamp"].dt.month == month)
        & (~df["is_online"])   # safe now
    ]

    if df.empty:
        return respond({
            "city": city,
            "year": year,
            "month": month,
            "average_amount": None,
            "count": 0,
        })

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

    df = _df_with_datetime()

    df = df[
        (df["merchant_state"] == state)
        & (df["timestamp"].dt.year == year)
        & (df["timestamp"].dt.month == month)
    ]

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
    mode = request.args.get("mode")          # "top" or "bottom"
    N = request.args.get("N", type=int)
    year = request.args.get("year", type=int)
    prev_years = request.args.get("prev_years", type=int)

    if not (mode and N and year):
        return respond({"error": "mode, N, year required"}), 400

    df = _df_with_datetime()

    if prev_years:
        years = list(range(year - prev_years, year + 1))
        df = df[df["timestamp"].dt.year.isin(years)]
    else:
        df = df[df["timestamp"].dt.year == year]

    if df.empty:
        return respond([])

    df_sorted = df.sort_values("amount", ascending=(mode == "bottom"))
    topN = df_sorted.head(N).reset_index()

    records = topN.to_dict(orient="records")

    # Convert timestamps to ISO strings
    for r in records:
        r["timestamp"] = r["timestamp"].isoformat()

    return respond(records)
