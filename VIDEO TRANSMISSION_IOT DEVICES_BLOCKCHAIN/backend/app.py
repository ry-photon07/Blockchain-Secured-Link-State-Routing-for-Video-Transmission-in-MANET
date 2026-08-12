import json
from flask import Flask, jsonify
from flask_cors import CORS
from pathlib import Path
import pandas as pd

app = Flask(__name__)
CORS(app)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = PROJECT_ROOT / "datasets"

@app.route("/api/nodes", methods=["GET"])
def get_nodes():
    trust_csv = DATASETS_DIR / "trust_values.csv"
    if not trust_csv.exists():
        return jsonify({"error": "trust_values.csv not found.", "nodes": []}), 404
        
    df = pd.read_csv(trust_csv)
    # Ensure NaN values are handled for JSON serialization
    df = df.fillna(0)
    nodes = df.to_dict(orient="records")
    return jsonify({"nodes": nodes})

@app.route("/api/ledger", methods=["GET"])
def get_ledger():
    ledger_json = DATASETS_DIR / "trust_ledger.json"
    if not ledger_json.exists():
        return jsonify({"ledger": []})
        
    try:
        with open(ledger_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify({"ledger": data})
    except Exception as e:
        return jsonify({"error": str(e), "ledger": []}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
