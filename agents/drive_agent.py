from datetime import datetime
import json
from typing import List, Any, Union
from dotenv import load_dotenv
from openai import OpenAI
import requests
from config.settings import settings
from tools.drive_tools import read_file, write_file, delete_file
from A2A_client.drive_agent.A2A_client_drive_agent import get_agent_cards,send_prompt
from constants import DRIVE_TOOLS,MCP_SERVER_URL,DRIVE_MODEL,DRIVE_SYSTEM



load_dotenv()
client = OpenAI(api_key=settings.OPENAI_API_KEY)





def llm(model: str, messages: List[dict], tools=None, auto: bool = False):
    return (
        client.chat.completions.create(
            model=model,
            messages=messages,
            functions=tools,
            temperature=0,
            function_call="auto" if auto else None,
        )
        .choices[0]
        .message
    )

def run_drive_agent(user_prompt: str, max_steps: int = 10, model: str = None) -> str:
    """Main entry point for Drive agent.
    
    Args:
        user_prompt: The user request.
        max_steps: Maximum number of conversation steps.
        model: The model to use for LLM calls (overrides DRIVE_MODEL if provided).
    """
    drive_model = model or DRIVE_MODEL
    messages = [
        {"role": "system", "content": DRIVE_SYSTEM + f"\nTime: {datetime.now():%Y-%m-%d %H:%M:%S}"},
        {"role": "user", "content": user_prompt},
    ]
    steps = 0
    while steps < max_steps:
        steps += 1
        msg = llm(drive_model, messages, tools=DRIVE_TOOLS, auto=True)
        if msg.function_call:
            name: str = msg.function_call.name
            args: dict[str, Any] = json.loads(msg.function_call.arguments or "{}")

            print(f"[Execute] {name} {args}\n")
            result = run_tool(name, args)
            print("Tool result:", result)
            messages.extend(
                [
                    {"role": "assistant", "content": "", "function_call": msg.function_call},
                    {"role": "function", "name": name, "content": str(result)},
                ]
            )


            continue
        return msg.content
    raise RuntimeError("Conversation did not complete")




def run_tool(tool_name: str, args: dict[str, Any]) -> Union[int, str, list[dict[str, Any]]]:
    """Send a tool invocation request to the MCP server and return the result OR an error message."""
    if tool_name == "list_agents":
        return get_agent_cards()

    if tool_name == "call_remote_agent":
        tgt   = args["target_agent_id"]
        prmpt = args["prompt"]
        return send_prompt(tgt, prmpt)
    payload = {"tool_name": tool_name, "args": args}
    try:
        response = requests.post(MCP_SERVER_URL, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("result", f"Error from MCP server: {data.get('error')}")
    except Exception as exc:
        return f"Request to MCP server failed: {exc}"



def execute_tool(prompt: str) -> str:

    try:
        return run_drive_agent(prompt)
    except Exception as exc:
        return f"Drive agent failed: {exc}"
