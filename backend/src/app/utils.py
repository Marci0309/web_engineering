# backend/src/app/utils.py
from flask import request, Response, jsonify
import pandas as pd
import math


def _clean_nans(value):
    """
    Recursively replace pandas/float NaN values with None
    so that jsonify produces valid JSON (NaN -> null).
    """
    # float NaN
    if isinstance(value, float) and math.isnan(value):
        return None

    # pandas scalar NaT / NA
    if isinstance(value, (pd._libs.tslibs.nattype.NaTType, pd._libs.missing.NAType)):
        return None

    # dict
    if isinstance(value, dict):
        return {k: _clean_nans(v) for k, v in value.items()}

    # list / tuple
    if isinstance(value, (list, tuple)):
        return [_clean_nans(v) for v in value]

    return value


def respond(data):
    """
    Return JSON (default) or CSV depending on:
    - ?format=json or ?format=csv query parameter
    - Accept header (application/json or text/csv)

    JSON is the default if nothing is specified.
    """

    fmt = (request.args.get("format") or "").lower()
    accept = request.headers.get("Accept", "")

    def to_df(obj):
        # already a DataFrame
        if isinstance(obj, pd.DataFrame):
            return obj
        # list of dicts / list of scalars
        if isinstance(obj, list):
            return pd.DataFrame(obj)
        # single dict
        if isinstance(obj, dict):
            return pd.DataFrame([obj])
        # fallback
        return pd.DataFrame([])

    # CSV requested explicitly or via Accept header
    if fmt == "csv" or "text/csv" in accept:
        df = to_df(data)
        csv_data = df.to_csv(index=False)
        return Response(csv_data, mimetype="text/csv")

    # Default: JSON representation
    # Handle DataFrame separately, then clean NaNs in nested structures
    if isinstance(data, pd.DataFrame):
        records = data.where(pd.notna(data), None).to_dict(orient="records")
        cleaned = _clean_nans(records)
        return jsonify(cleaned)

    cleaned = _clean_nans(data)
    return jsonify(cleaned)
