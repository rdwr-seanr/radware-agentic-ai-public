from flask import Flask, request, jsonify, abort
import requests, uuid
from typing import Dict

app = Flask(__name__)
registry: Dict[str, str] = {}


@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json(force=True)
        required = {"agent_id", "callback_url", "jwt"}
        if not required.issubset(data):
            abort(400, description="Missing fields in register call")

        registry[data["agent_id"]] = data["callback_url"]
        print("Registered:", data["agent_id"])
        return jsonify({"msg": "registered"}), 200
    except Exception as e:
        print("/register failed:", e)
        abort(500, description=str(e))
    
@app.route("/relay", methods=["POST"])
def relay():
    data = request.get_json(force=True)
    required = {"source_agent_id", "target_agent_id", "prompt", "jwt"}
    if not required.issubset(data):
        abort(400, description="Missing fields in relay call")

    target = data["target_agent_id"]
    if target not in registry:
        return jsonify({"error": "unknown target"}), 404

    payload = {
        "task_id": str(uuid.uuid4()),
        "prompt": data["prompt"],
        "jwt": data["jwt"],  # pass‑through JWT
        "source_agent_id": data["source_agent_id"],
    }
    resp = requests.post(registry[target], json=payload, timeout=30)
    resp.raise_for_status()
    return jsonify(resp.json()), 200


@app.route("/cards", methods=["GET"])
def list_cards():
    exclude_id = request.args.get("exclude_id")
    cards = []

    for agent_id, callback_url in registry.items():
        if agent_id == exclude_id:
            continue
        card_url = callback_url.replace("/a2a/handle", "/get_card")
        try:
            resp = requests.get(card_url, timeout=30)
            if resp.ok:
                cards.append(resp.json())
        except Exception as e:
            print(f"[cards] failed for {agent_id}: {e}")

    return jsonify(cards), 200


if __name__ == "__main__":
    app.run(port=7000, debug=True)