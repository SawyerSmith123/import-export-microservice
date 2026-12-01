"""
Import/Export Microservice: Flask REST API.

POST /export  JSON list of records -> CSV text
POST /import  CSV text (with header row) -> JSON list of records

Run: python service.py
Access at http://127.0.0.1:5002
"""

import csv
import io

from flask import Flask, Response, jsonify, request

app = Flask(__name__)


def error(message):
    # Build standard JSON error response (400)
    return jsonify({"error": message}), 400


def records_to_csv(records):
    # Convert a list of dicts to CSV text with a header row
    if not records:
        return ""
    # Header = every field name, in order of first appearance
    fields = []
    for record in records:
        for key in record:
            if key not in fields:
                fields.append(key)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue()


def csv_to_records(text):
    # Convert CSV text to a list of dicts
    reader = csv.DictReader(io.StringIO(text))
    return [dict(row) for row in reader]


@app.post("/export")
def export_data():
    # Read a JSON list of records and return as CSV text
    data = request.get_json(silent=True)
    if not isinstance(data, list):
        return error(
            "Request body must be valid JSON containing a list of records."
        )
    if not all(isinstance(item, dict) for item in data):
        return error("Every item in the list must be a JSON object (record).")
    for record in data:
        if any(isinstance(value, (dict, list)) for value in record.values()):
            return error("Nested objects/lists aren't supported as values.")
    return Response(records_to_csv(data), status=200, mimetype="text/csv")


@app.post("/import")
def import_data():
    # Read CSV text from request body and return JSON list
    text = request.get_data(as_text=True)
    if not text.strip():
        return error("CSV data is empty. Send CSV text with a header row.")
    try:
        records = csv_to_records(text)
    except csv.Error as exc:
        return error(f"CSV could not be parsed: {exc}")
    return jsonify(records), 200


if __name__ == "__main__":
    # Binds ONLY to the current computer
    app.run(host="127.0.0.1", port=5002, debug=False)
