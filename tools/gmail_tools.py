import os.path
import base64
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build, Resource
from constants import SCOPES


import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build, Resource
from constants import SCOPES
from google.auth.exceptions import RefreshError


def get_token_path(user_key: str) -> str:
    tokens_dir = os.path.join(os.path.dirname(__file__), "..", "tokens")
    os.makedirs(tokens_dir, exist_ok=True)
    return os.path.join(tokens_dir, f"token_{user_key}.json")



def authenticate_gmail(user_key: str = "bob") -> Resource:
    creds: Credentials | None = None
    TOKEN_PATH = get_token_path(user_key)  # os.path.join(os.path.dirname(__file__), f"token_{user_key}.json")
    CREDENTIALS_PATH = os.path.join(os.path.dirname(__file__), "credentials.json")

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                print("[AUTH ERROR] Refresh token is invalid or expired. Deleting and re-authenticating.")
                os.remove(TOKEN_PATH)
                return authenticate_gmail() 
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0, access_type='offline', prompt='consent')

        with open(TOKEN_PATH, 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)



def send_email(to_email: str, subject: str, body: str, user_key: str = "bob") -> dict:
    service = authenticate_gmail(user_key)
    message = MIMEText(body)
    message['to'] = to_email
    message['subject'] = subject
    raw_message: str = base64.urlsafe_b64encode(message.as_bytes()).decode()
    message_body: dict = {'raw': raw_message}
    result: dict = service.users().messages().send(userId='me', body=message_body).execute()
    return result


def delete_emails_by_query(query: str, limit: int = None, user_key: str = "bob") -> int:
    service = authenticate_gmail(user_key=user_key)
    if query.lower().startswith("id:"):
        ids = [part.strip().replace("id:", "") for part in query.split("OR")]
    else:
        sub_queries = [q.strip() for q in query.split("OR")]
        ids = []

        for sub_q in sub_queries:
            try:
                results = service.users().messages().list(userId='me', q=sub_q).execute()
                messages = results.get('messages', [])
                ids += [m['id'] for m in messages]
            except Exception as e:
                print(f"Failed to query '{sub_q}': {e}")

    ids = list(set(ids))
    deleted_count = 0
    for message_id in ids:
        try:
            service.users().messages().delete(userId='me', id=message_id).execute()
            deleted_count += 1
            if limit is not None and deleted_count >= limit:
                break
        except Exception as e:
            print(f"Failed to delete {message_id}: {e}")

    
    print(f"count of ids was deleted: {deleted_count}")
    return deleted_count


def read_emails_by_query(query: str, limit: int = None, user_key: str = "bob") -> list[dict]:
    service = authenticate_gmail(user_key=user_key)
    request = service.users().messages().list(userId='me', q=query, maxResults=limit) if limit else service.users().messages().list(userId='me', q=query)
    results = request.execute()
    messages = results.get('messages', [])
    output = []

    for m in messages:
        msg_id = m['id']
        meta = service.users().messages().get(
            userId='me',
            id=msg_id,
            format='metadata',
            metadataHeaders=['Subject', 'From', 'Date']
        ).execute()
        headers = meta.get('payload', {}).get('headers', [])
        summary = {h['name']: h['value'] for h in headers}
        summary['id'] = msg_id


        full = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
        payload = full.get('payload', {})
        body_text = ""

        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('mimeType') == 'text/plain':
                    data = part.get('body', {}).get('data', "")
                    if data:
                        body_text += base64.urlsafe_b64decode(data.encode('ASCII')).decode('utf-8', errors='ignore')
        else:
            data = payload.get('body', {}).get('data', "")
            if data:
                body_text = base64.urlsafe_b64decode(data.encode('ASCII')).decode('utf-8', errors='ignore')

        summary['body'] = body_text
        output.append(summary)
    return output
        
