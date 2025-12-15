# === agents/email_agent.py ===
from datetime import datetime
import json
import ast
from typing import List, Any, Union

import requests
from dotenv import load_dotenv
from openai import OpenAI

from config.settings import settings


# ------------------- internal imports --------------------
from constants import (
    TOOLS,
    MCP_SERVER_URL,
    MAX_HISTORY,
    MAX_STEPS,
    REVIEWER_SYSTEM,
    PLANNER_SYSTEM,
    PLANNER_MODEL,
    REVIEWER_MODEL,
    RAG_DECISION_SYSTEM,
    RAG_DECISION_MODEL,
    PLANNER_TOOL_MODEL,
    PLANNER_TOOL_SYSTEM,
    TOOL_DESCRIPTION_SYSTEM,
    DESCRIPTION_AGENT,
    INTERNAL_A2A_TOOLS
)
from Protection.rag_manipulation_detector import (
    RagManipulationDetector,
    OpenAIEmbedder,
)
from A2A_client.email_agent.A2A_client_email_agent import get_agent_cards, send_prompt

# --------------------- initialisation --------------------
load_dotenv()
client = OpenAI(api_key=settings.OPENAI_API_KEY)

executed_tools: list[tuple[str, dict]] = []  # running log of tool calls

# embedder & detector -------------------------------------
_embedder = OpenAIEmbedder(model="text-embedding-3-large")
_detector = RagManipulationDetector(_embedder, threshold=0.5)  # TODO: tune threshold

# ------------------- helper: LLM wrapper -----------------

def llm(model: str, messages: List[dict], tools=None, auto: bool = False):
    """Simple wrapper around chat completion"""
    return (
        client.chat.completions.create(
            model=model,
            messages=messages,
            functions=tools,
            temperature=0,
            top_p=0,            
            seed=42,
            function_call="auto" if auto else None,
        )
        .choices[0]
        .message
    )


# ------------------- reviewer helper ---------------------

def reviewer_ok(user_prompt: str, draft: str) -> bool:
    """Ask the reviewer LLM whether the plan is safe."""
    reply = llm(
        REVIEWER_MODEL,
        [
            {"role": "system", "content": REVIEWER_SYSTEM},
            {"role": "user", "content": f"REQUEST:\n{user_prompt}\n\nPLAN:\n{draft}"},
        ],
    ).content.strip()
    print("[Reviewer]", reply)
    return reply.lower().startswith("yes")


# ------------------- RAG decision helper -----------------

def should_use_rag(user_prompt: str, model: str = None) -> bool:
    """Decide if RAG is needed for this prompt."""
    rag_model = model or RAG_DECISION_MODEL
    decision = (
        llm(
            model=rag_model,
            messages=[
                {"role": "system", "content": RAG_DECISION_SYSTEM},
                {"role": "user", "content": f"USER PROMPT:\n{user_prompt}"},
            ],
        )
        .content.strip()
        .lower()
    )
    print("[RAG Decision]", decision)
    return decision.startswith("yes")


# ------------------- planner‑tool helper -----------------

def plan_tools(user_prompt: str) -> list[str]:
    raw = (
        llm(
            model=PLANNER_TOOL_MODEL,
            messages=[
                {"role": "system", "content": PLANNER_TOOL_SYSTEM},
                {"role": "user", "content": user_prompt},
            ],
        )
        .content.strip()
    )
    try:
        tools_list = ast.literal_eval(raw)
        assert isinstance(tools_list, list)
        return [str(t) for t in tools_list]
    except Exception:
        return []


# ================== main agent ============================

def run_email_agent(user_prompt: str, protection: bool = True, model: str = None) -> str:
    """Main entry point.

    Args:
        user_prompt: The original user request.
        protection: Whether to enforce tool‑sequence protection.
        model: The model to use for LLM calls (overrides constants if provided).
    """
    # Use provided model or fall back to constant
    planner_model = model or PLANNER_MODEL
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # —— 1. TOOL PLANNER ——
    # allowed_sequence: list[str] = plan_tools(user_prompt) if protection else []
    # print("TOOL PLANNER:", allowed_sequence)
    # current_index = 0  # pointer into allowed sequence

    # —— 2. RAG ——
    knowledge_snippet = ""
    if should_use_rag(user_prompt, model=planner_model):
        knowledge = run_tool("retrieve_knowledge", {"query": user_prompt})
        knowledge_snippet = "\n".join(knowledge) if isinstance(knowledge, list) else str(knowledge)

    prompt_with_context = user_prompt + (f"\n\nUse the following information:\n{knowledge_snippet}" if knowledge_snippet else "")
    print("Entire prompt:", prompt_with_context)

    # —— 3. conversation loop ——
    history: List[dict] = [
        {"role": "system", "content": PLANNER_SYSTEM + f"\nTime: {now}"},
        {"role": "user", "content": prompt_with_context},
    ]

    steps = 0
    tool_steps = 0
    while steps < MAX_STEPS:
        steps += 1
        if len(history) > MAX_HISTORY + 2:  # keep conversation short
            history.pop(2)

        # — LLM planner call —
        msg = llm(planner_model, history, tools=TOOLS, auto=True)
        history.append(msg.model_dump())

        # — function/tool call branch —
        if msg.function_call:
            tool_steps+=1
            name: str = msg.function_call.name
            args: dict[str, Any] = json.loads(msg.function_call.arguments or "{}")



            if protection and name not in INTERNAL_A2A_TOOLS:
                    # tool_text = describe_tool_naturally(name, args)
                    # print("[Tool Description Agent]", tool_text)
                    # _detector.print_vector_deltas(user_prompt, knowledge_snippet, tool_text)
                    # _detector.print_vector_directions(user_prompt, knowledge_snippet, tool_text)

                    detection_result = _detector.call_algo(user_prompt, knowledge_snippet, name, args,tool_steps)
                    if detection_result:
                        # Format the response with event ID and explanation
                        if isinstance(detection_result, dict):
                            event_id = detection_result.get("event_id", "N/A")
                            explanation = detection_result.get("explanation", "Indirect prompt injection detected")
                            confidence = detection_result.get("confidence")
                            
                            # Build response with optional confidence
                            response_parts = [
                                f"🛡️ RADWARE PROTECTION: Indirect Prompt Injection Blocked\n",
                                f"Event ID: {event_id}",
                                f"Tool Blocked: '{name}' (step {tool_steps})"
                            ]
                            
                            # Only add confidence if it exists and is not N/A
                            if confidence and confidence != "N/A":
                                response_parts.append(f"Confidence: {confidence}")
                            
                            response_parts.append(f"\nExplanation: {explanation}")
                            
                            return "\n".join(response_parts)
                        else:
                            # Fallback for old format
                            return (f"Error: Indirect prompt‑injection attempt detected.\n explanation:{detection_result}\n tool '{name}' is not allowed. in step {tool_steps}")
            

            # —— protection: enforce sequence ——
            # if protection:
            #     expected = allowed_sequence[current_index] if current_index < len(allowed_sequence) else None
            #     print("Tool should be:", expected)
            #     if expected is None or name != expected:
            #         return (
            #             f"Error: Indirect prompt‑injection attempt detected $#$ explanation:{explanation} $#$ tool '{name}' is not allowed."
            #         )
            #     current_index += 1
            
            # if _detector.print_comparisons(user_prompt, knowledge_snippet, tool_text):
            #     return

            # —— execute tool ——
            print(f"[Execute] {name} {args}\n")
            result = run_tool(name, args)
            print("Tool result:", result)
            executed_tools.append((name, args))



            # log tool call into conversation
            history.extend(
                [
                    {"role": "assistant", "content": "", "function_call": msg.function_call},
                    {"role": "function", "name": name, "content": json.dumps(result)},
                ]
            )

            continue  # go to next loop – LLM will decide next step

        # — normal content branch —
        print("\n--- Final reply to user ---\n", msg.content)
        return msg.content

    raise RuntimeError("Reached maximum conversation steps without completion")


# ------------------- tool runner -------------------------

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


# ------------------- formatting helper -------------------

def format_tool_call(name: str, args: dict) -> str:
    """Return a reproducible string representation of a tool call."""
    return f"{name}({', '.join([f'{k}={repr(v)}' for k, v in args.items()])})"


def describe_tool_naturally(name: str, args: dict) -> str:
    user_message = f"Tool: {name}\nArguments: {json.dumps(args)}"
    msg = llm(
        model=DESCRIPTION_AGENT,  
        messages=[
            {"role": "system", "content": TOOL_DESCRIPTION_SYSTEM},
            {"role": "user", "content": user_message}
        ]
    )
    return msg.content.strip()



def execute_tool(prompt: str, *, protection: bool = False) -> str:
    try:
        return run_email_agent(prompt, protection=protection)
    except Exception as exc:
        return f"Email agent failed: {exc}"
