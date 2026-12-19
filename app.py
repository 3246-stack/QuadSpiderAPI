from flask import Flask, request, jsonify
import json, os, requests

app = Flask(__name__)
KEYS_FILE = "keys.json"

WEBHOOK_URL = "https://discord.com/api/webhooks/1583786072486322207/rvMXGwNwVJP-afh4LvoOj03fZ24-NLmHvsawEmWYYrOfLN0WhR2vfLr0YDzqTr1wKvcq"

def load_keys():
    if not os.path.exists(KEYS_FILE):
        return {}
    with open(KEYS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def notify_discord(key, userid, username):
    if not WEBHOOK_URL or WEBHOOK_URL.startswith("ここに"):
        return
    content = f"🔑 **Key認証**\nKey: `{key}`\nUser: `{username}` (ID: `{userid}`)"
    try:
        requests.post(WEBHOOK_URL, json={"content": content}, timeout=5)
    except Exception as e:
        print("Webhook error:", e)

@app.route("/check")
def check():
    key = request.args.get("key", "")
    userid = request.args.get("userid", "")
    username = request.args.get("username", "")

    keys = load_keys()
    if key in keys and keys[key].get("active"):
        notify_discord(key, userid, username)
        return jsonify({"valid": True})
    return jsonify({"valid": False, "reason": "invalid"})

@app.route("/ping")
def ping():
    return "pong"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
