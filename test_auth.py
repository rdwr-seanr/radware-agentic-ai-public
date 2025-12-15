#!/usr/bin/env python3
"""Test authentication for all accounts"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from tools.gmail_tools import authenticate_gmail

accounts = ["alice", "bob", "ceo", "hr"]

for account in accounts:
    try:
        print(f"\n=== Testing {account} ===")
        service = authenticate_gmail(user_key=account)
        profile = service.users().getProfile(userId='me').execute()
        email = profile.get('emailAddress')
        print(f"✓ {account}: Connected as {email}")
    except Exception as e:
        print(f"✗ {account}: ERROR - {type(e).__name__}: {e}")
