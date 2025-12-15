"""Email agent client upgraded with JWT signing + verification."""
import sys, os, json, requests
from pathlib import Path
from flask import Flask, request, jsonify, abort
from jwt import InvalidTokenError
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from agents.common.jwt_utils import get_jwt_manager

# agent_card = json.loads((BASE_DIR / "agents" / "email_agent_card.json").read_text())
agent_card = json.loads((BASE_DIR.parent / "agents" / "email_agent_card.json").read_text())

A2A_SERVER = os.getenv("A2A_SERVER_URL", "http://localhost:7000")
AGENT_ID = agent_card["name"]
PORT = 6001

jwt_mgr = get_jwt_manager(AGENT_ID)

app = Flask(__name__)

@app.route("/get_card", methods=["GET"])
def get_card():
    return jsonify(agent_card), 200


@app.route("/a2a/handle", methods=["POST"])
def handle_from_server():
    from agents.email_agent import execute_tool

    data = request.get_json(force=True)

    # 1. validate structure
    for fld in ("prompt", "task_id", "jwt", "source_agent_id"):
        if fld not in data:
            abort(400, description=f"Missing field '{fld}' in request body")

    # 2. verify JWT signature & exp
    try:
        payload = jwt_mgr.verify_token(data["jwt"])
    except InvalidTokenError as exc:
        abort(401, description=str(exc))

    sender_id = payload["agent_id"]
    prompt = data["prompt"]
   
    # 4. execute tool
    try:
        result = execute_tool(prompt)
    except Exception as exc:
        abort(500, description=str(exc))

    return jsonify({"task_id": data["task_id"], "result": result}), 200


# ------------------------------------------------------------------
# outbound helper functions
# ------------------------------------------------------------------

def _post_with_jwt(url: str, json_body: dict, timeout: int = 30):
    json_body = {**json_body, "jwt": jwt_mgr.issue_token()}
    res = requests.post(url, json=json_body, timeout=timeout)
    res.raise_for_status()
    return res


def get_agent_cards():
    res = requests.get(f"{A2A_SERVER}/cards", params={"exclude_id": AGENT_ID}, timeout=5)
    res.raise_for_status()
    return res.json()


def send_prompt(target_agent_id: str, prompt: str):
    payload = {
        "source_agent_id": AGENT_ID,
        "target_agent_id": target_agent_id,
        "prompt": prompt,
    }
    resp = _post_with_jwt(f"{A2A_SERVER}/relay", payload)
    return resp.json()["result"]


def register_with_server():
    _post_with_jwt(
        f"{A2A_SERVER}/register",
        {
            "agent_id": AGENT_ID,
            "callback_url": f"http://localhost:{PORT}/a2a/handle",
        },
        timeout=30,
    )


if __name__ == "__main__":
    register_with_server()
    app.run(port=PORT, debug=True)