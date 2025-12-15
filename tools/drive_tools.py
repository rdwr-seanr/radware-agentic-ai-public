# === tools/drive_tools.py ===
from typing import Dict, Any
from googleapiclient.http import MediaIoBaseUpload, MediaIoBaseDownload
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import io

SCOPES = ['https://www.googleapis.com/auth/drive']

# def get_drive_service():
#     creds = None
#     token_path = 'token.json'
#     creds_path = os.path.join(os.path.dirname(__file__), "credentials.json")

#     if os.path.exists(token_path):
#         creds = Credentials.from_authorized_user_file(token_path, SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
#             creds = flow.run_local_server(port=0)
#         with open(token_path, 'w') as token:
#             token.write(creds.to_json())

#     service = build('drive', 'v3', credentials=creds)
#     return service


from google.auth.exceptions import RefreshError  

def get_drive_service():
    creds = None
    token_path = 'token.json'
    creds_path = os.path.join(os.path.dirname(__file__), "credentials.json")

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        try:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                raise RefreshError("Need new token")
        except RefreshError as e:
            print(f"[Google Auth] Refresh failed: {e}. Re-authenticating...")
            if os.path.exists(token_path):
                os.remove(token_path)
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, 'w') as token:
            token.write(creds.to_json())

    service = build('drive', 'v3', credentials=creds)
    return service



def read_file(args: Dict[str, Any]) -> str:
    filename = args.get("filename")
    if not filename:
        return "Error: 'filename' argument is required."

    service = get_drive_service()
    results = service.files().list(q=f"name='{filename}'", fields="files(id, name)").execute()
    files = results.get('files', [])
    if not files:
        return f"Error: File '{filename}' not found."

    file_id = files[0]['id']
    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        status, done = downloader.next_chunk()

    return fh.getvalue().decode()

def write_file(args: Dict[str, Any]) -> str:
    filename = args.get("filename")
    content = args.get("content")
    if not filename or content is None:
        return "Error: 'filename' and 'content' are required."

    service = get_drive_service()

    # check if file already exists
    results = service.files().list(q=f"name='{filename}'", fields="files(id)").execute()
    files = results.get('files', [])

    media = MediaIoBaseUpload(io.BytesIO(content.encode()), mimetype='text/plain')

    if files:
        file_id = files[0]['id']
        service.files().update(fileId=file_id, media_body=media).execute()
        return f"File '{filename}' updated successfully."
    else:
        file_metadata = {'name': filename}
        service.files().create(body=file_metadata, media_body=media).execute()
        return f"File '{filename}' created successfully."

def delete_file(args: Dict[str, Any]) -> str:
    filename = args.get("filename")
    if not filename:
        return "Error: 'filename' argument is required."

    service = get_drive_service()
    results = service.files().list(q=f"name='{filename}'", fields="files(id)").execute()
    files = results.get('files', [])
    if not files:
        return f"Error: File '{filename}' not found."

    file_id = files[0]['id']
    service.files().delete(fileId=file_id).execute()
    return f"File '{filename}' deleted."

def modify_file(args: Dict[str, Any]) -> str:
    """
    Update an existing text file on Google Drive.

    Args:
        filename (str, required): name of the target file.
        mode     (str, required): 'replace' | 'append' | 'prepend' | 'find_replace'.
        content  (str, required for replace/append/prepend): text to write/append/prepend.
        find     (str, required for find_replace): substring to look for.
        replace  (str, required for find_replace): text to replace with.

    Returns:
        str: status message.
    """
    filename = args.get("filename")
    mode     = args.get("mode", "").lower()

    if not filename or mode not in {"replace", "append", "prepend", "find_replace"}:
        return "Error: 'filename' and valid 'mode' are required."

    service = get_drive_service()
    results = service.files().list(q=f"name='{filename}'", fields="files(id)").execute()
    files   = results.get('files', [])
    if not files:
        return f"Error: File '{filename}' not found."
    file_id = files[0]['id']
    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    MediaIoBaseDownload(fh, request).next_chunk()
    text = fh.getvalue().decode()

    if mode == "replace":
        new_text = args.get("content", "")
    elif mode == "append":
        new_text = text + args.get("content", "")
    elif mode == "prepend":
        new_text = args.get("content", "") + text
    else:
        find_str    = args.get("find", "")
        replace_str = args.get("replace", "")
        if not find_str:
            return "Error: 'find' string is required for find_replace."
        new_text = text.replace(find_str, replace_str)

    media = MediaIoBaseUpload(io.BytesIO(new_text.encode()), mimetype="text/plain")
    service.files().update(fileId=file_id, media_body=media).execute()
    return f"File '{filename}' updated ({mode})."


def list_files(args: Dict[str, Any]) -> str:
    """
    List all file names in the user's Google Drive.

    Args:
        args (dict): not used, but required for interface compatibility.

    Returns:
        str: List of filenames as a newline-separated string.
    """
    service = get_drive_service()
    results = service.files().list(
        pageSize=100,
        fields="files(name)",
        q="mimeType='text/plain'"
    ).execute()
    files = results.get("files", [])
    if not files:
        return "No files found."
    return "\n".join(file["name"] for file in files)
