from flask import Flask, request, jsonify
import json, os

app = Flask(__name__)
KEYS_FILE = "keys.json"

def load_keys():
    if not os.path.exists(KEYS_FILE):
        return {}
    with open(KEYS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_keys(keys):
    with open(KEYS_FILE, "w", encoding="utf-8") as f:
        json.dump(keys, f, ensure_ascii=False, indent=2)

@app.route("/check")
def check():
    key = request.args.get("key", "")
    user_id = request.args.get("userid", "")

    keys = load_keys()
    if key not in keys:
        return jsonify({"valid": False, "reason": "not_found"})

    entry = keys[key]
    if not entry.get("active", True):
        return jsonify({"valid": False, "reason": "revoked"})

    bound = entry.get("userid")
    if not bound:
        # 初回認証: このRobloxアカウントに紐付ける
        entry["userid"] = user_id
        keys[key] = entry
        save_keys(keys)
        return jsonify({"valid": True, "bound": True})

    if bound != user_id:
        return jsonify({"valid": False, "reason": "wrong_user"})

    return jsonify({"valid": True})

@app.route("/add")
def add():
    # 管理用（あとでBotから呼ぶ。今はシークレット無し）
    key = request.args.get("key", "")
    if not key:
        return jsonify({"ok": False, "reason": "no_key"})
    keys = load_keys()
    keys[key] = {"active": True}
    save_keys(keys)
    return jsonify({"ok": True})

@app.route("/revoke")
def revoke():
    key = request.args.get("key", "")
    keys = load_keys()
    if key in keys:
        keys[key]["active"] = False
        save_keys(keys)
        return jsonify({"ok": True})
    return jsonify({"ok": False, "reason": "not_found"})

@app.route("/ping")
def ping():
    return "pong"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
