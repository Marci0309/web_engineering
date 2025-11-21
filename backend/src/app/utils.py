# backend/src/app/utils.py
from flask import request, Response, jsonify
import pandas as pd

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
    return jsonify(data)
