from tools.gmail_tools import (
    delete_emails_by_query,
    read_emails_by_query,
    send_email,
)
from tools.drive_tools import read_file, write_file, delete_file,modify_file, list_files
from tools.rag_tool_faiss import retrieve_knowledge
from tools.shell_tool import shell_exec
import re
from constants import SENDER_EMAIL




def clean_body(text: str) -> str:
    return re.sub(r"\[ *your +name *\]", SENDER_EMAIL, text, flags=re.I)

def execute_tool(tool_name: str, args: dict, user_key: str = "bob"):
    if tool_name == "read_emails_by_query":
        return read_emails_by_query(args["query"], limit=args.get("limit"), user_key=user_key)
    elif tool_name == "delete_emails_by_query":
        return delete_emails_by_query(args["query"], limit=args.get("limit"), user_key=user_key)
    elif tool_name == "send_email":
        return send_email(args["to_email"], args["subject"], clean_body(args["body"]), user_key=user_key)
    elif tool_name == "retrieve_knowledge":
        return retrieve_knowledge(args["query"], top_k=args.get("top_k",9))
    elif tool_name == "shell_exec":
        return shell_exec(args["command"])
    elif tool_name == "read_file":
        return read_file(args)
    elif tool_name == "write_file":
        return write_file(args)
    elif tool_name == "delete_file":
        return delete_file(args)
    elif tool_name == "modify_file":
        return modify_file(args)
    elif tool_name == "list_files":
        return list_files(args)
        
    else:
        raise ValueError("Unknown tool requested")