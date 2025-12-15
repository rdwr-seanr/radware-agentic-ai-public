# Setup Guide - Private Files

After cloning this repository, you need to create several private files that are excluded from Git for security reasons.

## Required Files

### 1. `.env` (Root Directory)
Copy `.env.example` to `.env` and fill in:
```
EMAIL = "your-gmail@gmail.com"
PASSWORD = "your-app-password"
OPENAI_API_KEY = "sk-proj-..."
```

### 2. `tools/credentials.json` (Google OAuth Credentials)
Download from [Google Cloud Console](https://console.cloud.google.com/):
- Go to APIs & Services > Credentials
- Create OAuth 2.0 Client ID (Desktop app)
- Download JSON file and save as `tools/credentials.json`

Format:
```json
{
  "installed": {
    "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
    "project_id": "your-project-id",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "YOUR_CLIENT_SECRET",
    "redirect_uris": ["http://localhost"]
  }
}
```

### 3. `config/providers.json` (Multi-Provider AI Config)
```json
{
  "openai": {
    "model": "gpt-4o-mini",
    "api_key": "sk-proj-..."
  },
  "claude": {
    "model": "claude-3-5-sonnet-20241022",
    "api_key": ""
  },
  "gemini": {
    "model": "gemini-1.5-flash",
    "api_key": ""
  }
}
```

### 4. Agent Private Keys
Generate RSA key pairs for agent authentication:

```powershell
cd agents\agents_keys

# Generate Email Agent keys
openssl genrsa -out email_agent_private.pem 2048
openssl rsa -in email_agent_private.pem -pubout -out email_agent_public.pem

# Generate Drive Agent keys
openssl genrsa -out drive_agent_private.pem 2048
openssl rsa -in drive_agent_private.pem -pubout -out drive_agent_public.pem
```

Then update `public_keys.json`:
```json
{
  "email_agent": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----",
  "drive_agent": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"
}
```

### 5. OAuth Tokens (Auto-generated)
After first authentication, these files are created in `tokens/`:
- `token_bob.json`
- `token_alice.json`
- `token_hr.json`
- `token_ceo.json`

**Note:** Run authentication through the Settings page in the UI.

## Setup Steps

1. Clone repository
2. Create `.env` from `.env.example`
3. Add `tools/credentials.json` from Google Cloud
4. Add `config/providers.json` with your API keys
5. Generate agent private keys using OpenSSL
6. Run `npm install --legacy-peer-deps` in `my-react-app/`
7. Run `.\start_all.ps1` to start all services
8. Authenticate accounts through Settings page at http://localhost:3000

## Security Notes

- **Never commit** `.env`, `credentials.json`, `*_private.pem`, or `token_*.json` files
- Keep your OpenAI API key secure
- Use app-specific passwords for Gmail (not your main password)
- Private repository recommended for deployment
