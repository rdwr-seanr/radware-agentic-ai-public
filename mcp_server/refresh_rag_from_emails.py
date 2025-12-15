import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.gmail_tools import read_emails_by_query
from tools.rag_tool_faiss import initialize_index

def build_documents_from_emails(limit: int = 100, session_id: str = None):
    """
    Build documents from emails across all accounts (bob, alice, ceo, hr)
    Filter Bob's emails by session ID for multi-user isolation
    """
    all_documents = []
    accounts = ['bob', 'alice', 'ceo', 'hr']
    
    for account in accounts:
        try:
            # Filter Bob's inbox by session ID, show all for others
            if account == 'bob' and session_id:
                # Gmail requires quotes around session tag with brackets
                query = f'subject:"[{session_id}]"'
            else:
                query = "in:inbox"
            
            print(f"[RAG] Building docs for {account} with query: {query}")
            emails = read_emails_by_query(query, limit=limit, user_key=account)
            print(f"[RAG] Found {len(emails)} emails for {account}")
            
            for email in emails:
                subject = email.get("Subject", "(no subject)")
                body = email.get("body", "")
                doc = f"Email Subject: {subject}\\nEmail Body: {body}"
                all_documents.append(doc)
        except Exception as e:
            print(f"[RAG WARNING] Failed to fetch emails from {account}: {e}")
            continue
    
    return all_documents

def refresh_rag_from_emails(limit: int = 100, session_id: str = None):
    """
    Refresh RAG index from emails across all accounts
    
    Args:
        limit: Maximum emails per account
        session_id: Optional session ID to filter emails
    """
    docs = build_documents_from_emails(limit, session_id)
    initialize_index(docs)
    print(f"[RAG] Index replaced with {len(docs)} emails{f' (session: {session_id})' if session_id else ''}.")




if __name__ == "__main__":
    refresh_rag_from_emails()
