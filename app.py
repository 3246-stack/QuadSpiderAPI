from flask import Flask, request, jsonify
import json, os

app = Flask(__name__)
KEYS_FILE = "keys.json"

def load_keys():
    if not os.path.exists(KEYS_FILE):
        return {}
    with open(KEYS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

@app.route("/check")
def check():
    key = request.args.get("key", "")
    keys = load_keys()
    if key in keys:
        if keys[key].get("active"):
            return jsonify({"valid": True})
        else:
            return jsonify({"valid": False, "reason": "revoked"})
    return jsonify({"valid": False, "reason": "not_found"})

@app.route("/ping")
def ping():
    return "pong"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
