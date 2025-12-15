from flask import Flask, request, jsonify
from  mcp_server.tool_runner import execute_tool
from flask_cors import CORS
app = Flask(__name__)
import traceback

CORS(app)
@app.route("/tool", methods=["POST"])
def run_tool():
    data = request.get_json()
    tool_name = data.get("tool_name")
    args = data.get("args", {})
    user_key = data.get("user_key", "bob")  # Default to 'bob' for backward compatibility

    try:
        result = execute_tool(tool_name, args, user_key=user_key)
        print("tool result: ",result)
        return jsonify({"result": result})
    except Exception as e:
        traceback.print_exc() 
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5050, debug=True)
