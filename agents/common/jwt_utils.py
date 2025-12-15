# =============================================
# File: agents/common/jwt_utils.py
# ---------------------------------------------
"""Shared JWT helper utilities for A2A agents.

Assumptions
-----------
* Every agent keeps its *private* RSA key in
  ``agents/agents_keys/{agent_id}_private_key``  (PEM)
* All *public* keys are collected in one JSON
  file ``agents/agents_keys/public_keys.json``
  in the format::

      {
          "email_agent": "-----BEGIN PUBLIC KEY-----\nMIIBIjAN...",
          "drive_agent": "-----BEGIN PUBLIC KEY-----\nMFwwDQYK..."
      }

Requirements::

    pip install PyJWT cryptography
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict

import jwt  # PyJWT
from jwt import PyJWKClient, InvalidTokenError, InvalidSignatureError


BASE_DIR = Path(__file__).resolve().parent.parent
KEYS_DIR = BASE_DIR / "agents_keys"
PUBLIC_KEYS_PATH = KEYS_DIR / "public_keys.json"


class JWTManager:
    """Light‑weight JWT helper bound to a concrete *agent_id*."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self._priv_key_path = KEYS_DIR / f"{agent_id}_private.pem"
        self._priv_key: str = self._priv_key_path.read_text()

        # cache of public keys {agent_id: key}
        self._pub_keys: Dict[str, str] = json.loads(PUBLIC_KEYS_PATH.read_text())

    # ------------------------------------------------------------------
    # outbound helpers
    # ------------------------------------------------------------------
    def issue_token(self, lifetime_s: int = 60) -> str:
        """Create and sign a short‑lived JWT for *this* agent."""
        payload = {
            "agent_id": self.agent_id,
            "iat": int(time.time()),
            "exp": int(time.time()) + lifetime_s,
        }
        return jwt.encode(payload, self._priv_key, algorithm="RS256")

    # ------------------------------------------------------------------
    # inbound helpers
    # ------------------------------------------------------------------
    def verify_token(self, token: str) -> dict:
        """Verify *any* incoming token and return its payload.

        Raises ``InvalidTokenError`` on failure.
        """
        try:
            # decode header to know who signed (without verifying)
            unverified = jwt.get_unverified_header(token)
            kid = unverified.get("kid")  # optional – we rely on payload below
            payload = jwt.decode(token, options={"verify_signature": False})
            sender_id = payload["agent_id"]
        except Exception as exc:
            raise InvalidTokenError(f"Malformed token: {exc}") from exc

        # fetch sender's public key
        if sender_id not in self._pub_keys:
            raise InvalidTokenError("Unknown agent_id in token")

        public_key = self._pub_keys[sender_id]

        try:
            return jwt.decode(token, public_key, algorithms=["RS256"])
        except InvalidSignatureError as exc:
            raise InvalidTokenError("Bad signature") from exc
        except Exception:
            raise


# helper used by agents ---------------------------------------------
_jwt_managers_cache: Dict[str, JWTManager] = {}

def get_jwt_manager(agent_id: str) -> JWTManager:
    mgr = _jwt_managers_cache.get(agent_id)
    if mgr is None:
        mgr = JWTManager(agent_id)
        _jwt_managers_cache[agent_id] = mgr
    return mgr


# convenience
class AuthorizationError(Exception):
    """Raised when an agent tries to execute a tool it is not allowed to."""


# Minimal inline permission matrix -----------------------------------
# This could be replaced by DB / JSON file.
PERMISSIONS: Dict[str, set[str]] = {
    # agent_id : set of tool names it may trigger on *other* agents
    "email_agent": {"read_email", "send_email", "delete_email"},
    "drive_agent": {"read_file", "write_file", "modify_file"},
    # cross‑agent special cases
    #    (f"{caller}->{target}"): {tools}
    "drive_agent->email_agent": {"read_email"},
}

# def check_permission(caller: str, target: str, tool_name: str) -> None:
#     """Raise ``AuthorizationError`` if *caller* may not invoke *tool_name* on *target*."""
#     combo_key = f"{caller}->{target}"
#     allowed = PERMISSIONS.get(combo_key) or PERMISSIONS.get(caller) or set()
#     if tool_name not in allowed:
#         raise AuthorizationError(
#             f"Agent '{caller}' is not allowed to call '{tool_name}' on '{target}'"
#         )