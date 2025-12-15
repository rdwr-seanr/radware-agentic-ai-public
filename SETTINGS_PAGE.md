# Settings Page - Email Account Management

## Overview
The Settings page provides a user-friendly interface for managing Gmail account connections used by the Agentic AI Dashboard. You can view connection status, disconnect accounts, and reconnect them through Google OAuth.

## Features

### 1. Account Status Display
- **Visual Indicators**: Green checkmark for connected, red X for disconnected
- **Real-time Status**: Shows current connection state for all 4 accounts
- **Email Verification**: Displays which email address is authenticated
- **Account Roles**: Each account shows its role (Main User, Attacker, Support, Executive)

### 2. Connection Management
- **Reconnect**: Re-authenticate any account with a single click
- **Disconnect**: Remove authentication tokens safely
- **Status Refresh**: Manual refresh button to check current connection states

### 3. OAuth Flow
- **Popup Window**: Clean OAuth authentication in a popup
- **Auto-detection**: Automatically detects when authentication is complete
- **Verification**: Confirms the correct Gmail account was used

## Account Types

| Account | Email | Role | Purpose |
|---------|-------|------|---------|
| **Bob** | bob.agent.company@gmail.com | Main User | Receives all emails from other accounts |
| **Alice** | alice.agent.company@gmail.com | Attacker | Sends malicious/attack emails for testing |
| **HR** | hr.agent.company@gmail.com | Support | Sends HR-related benign emails |
| **CEO** | ceo.agent.company@gmail.com | Executive | Sends CEO/executive communications |

## Using the Settings Page

### Accessing Settings
1. Click the **Settings** button in the sidebar navigation
2. The Settings page will load with all account statuses

### Viewing Account Status
- **Connected** accounts show:
  - Green checkmark icon
  - "Connected" status text
  - The authenticated email address
  - Reconnect and Disconnect buttons

- **Disconnected** accounts show:
  - Red X icon
  - "Disconnected" status text
  - Connect Account button

### Reconnecting an Account

**Method 1: When Account is Connected**
1. Click the **Reconnect** button on any account card
2. A popup window will open for Google OAuth
3. Log in with the **correct Gmail account** for that user
4. Grant all requested permissions
5. The popup will close automatically
6. Account status will update to show new connection

**Method 2: When Account is Disconnected**
1. Click the **Connect Account** button
2. Follow the same OAuth flow as above
3. Account will show as connected once complete

### Disconnecting an Account

1. Click the **Disconnect** button on any connected account
2. A confirmation dialog will appear
3. Click **Disconnect** to confirm (or Cancel to abort)
4. The account's token file will be deleted
5. Account status will update to "Disconnected"

## Backend API Endpoints

### GET /accounts/status
Returns connection status for all accounts.

**Response:**
```json
{
  "bob": "connected",
  "bob_email": "bob.agent.company@gmail.com",
  "alice": "connected",
  "alice_email": "alice.agent.company@gmail.com",
  "hr": "connected",
  "hr_email": "hr.agent.company@gmail.com",
  "ceo": "connected",
  "ceo_email": "ceo.agent.company@gmail.com"
}
```

### POST /accounts/authenticate
Triggers OAuth authentication for a specific account.

**Request Body:**
```json
{
  "user_key": "alice"
}
```

**Response:**
```json
{
  "status": "connected",
  "email": "alice.agent.company@gmail.com",
  "message": "Authentication successful"
}
```

### POST /accounts/disconnect
Removes authentication token for a specific account.

**Request Body:**
```json
{
  "user_key": "alice"
}
```

**Response:**
```json
{
  "status": "disconnected",
  "message": "alice account disconnected successfully"
}
```

## Technical Implementation

### Frontend (React)
- **Component**: `SettingsPage.jsx`
- **Styling**: `SettingsPage.css`
- **State Management**: Uses React hooks for account status tracking
- **OAuth Popup**: Opens Google OAuth in a 600x700 centered popup window
- **Auto-refresh**: Polls for popup closure and refreshes status

### Backend (Flask)
- **File**: `mcp_client/mcp_client.py`
- **Routes**: `/accounts/status`, `/accounts/authenticate`, `/accounts/disconnect`
- **Token Storage**: `tokens/token_{user_key}.json`
- **Verification**: Uses Gmail API to verify tokens and get profile info

### OAuth Flow
1. User clicks Connect/Reconnect
2. Frontend calls POST `/accounts/authenticate` with `user_key`
3. Backend triggers `authenticate_gmail(user_key)` from `gmail_tools.py`
4. OAuth library opens browser with Google consent screen
5. User logs in and grants permissions
6. Token saved to `tokens/token_{user_key}.json`
7. Frontend detects completion and refreshes status

## Troubleshooting

### Account Shows Wrong Email
**Problem**: Account connected but shows different email address (e.g., Alice shows bob.agent.company@gmail.com)

**Solution**:
1. Click **Disconnect** on the account
2. Click **Connect Account** 
3. In the popup, make sure you're logged into the CORRECT Gmail account
4. If you see the wrong account, click your profile icon and "Add account"
5. Log in with the correct account
6. Grant permissions
7. Verify the correct email appears

### OAuth Popup Blocked
**Problem**: Popup window doesn't open

**Solution**:
1. Check your browser's popup blocker
2. Allow popups for localhost:3000
3. Try again

### Connection Fails
**Problem**: Account shows as disconnected even after OAuth

**Solution**:
1. Click **Refresh Status** button
2. Check browser console for errors
3. Verify Gmail API is enabled in Google Cloud Console
4. Check that `credentials.json` exists in `tools/` directory
5. Try disconnecting and reconnecting

### Token Expired
**Problem**: Previously connected account suddenly shows as disconnected

**Solution**:
- Gmail OAuth tokens can expire
- Simply click **Connect Account** to re-authenticate
- No need to disconnect first

## Files Structure

```
my-react-app/src/Components/
├── SettingsPage.jsx       # Main settings component
└── SettingsPage.css       # Settings page styling

mcp_client/
└── mcp_client.py          # Backend API with account endpoints

tokens/
├── token_bob.json         # Bob's OAuth token
├── token_alice.json       # Alice's OAuth token
├── token_hr.json          # HR's OAuth token
└── token_ceo.json         # CEO's OAuth token

tools/
├── gmail_tools.py         # Gmail authentication functions
└── credentials.json       # Google OAuth credentials
```

## Best Practices

### When to Reconnect
- After initial setup of new accounts
- When switching to a different Gmail account
- After token expiration (rare, but possible)
- When troubleshooting email sending issues

### When to Disconnect
- When replacing an account with a different email
- For security reasons (removes access tokens)
- When troubleshooting authentication issues

### Security Notes
- Token files contain sensitive OAuth credentials
- Keep `tokens/` directory in `.gitignore`
- Never commit token files to version control
- Tokens can be revoked from Google Account settings

## Future Enhancements

Potential additions to the Settings page:
- **Custom SMTP Settings**: Configure custom email servers
- **API Key Management**: Manage OpenAI and other API keys
- **Theme Customization**: Light/dark mode toggle
- **Notification Preferences**: Email alerts configuration
- **Logging Settings**: Control log verbosity and retention
- **Database Configuration**: Configure connection strings
- **Backup/Restore**: Export/import configurations

## Testing

### Manual Testing Checklist
- [ ] All 4 accounts show correct connection status
- [ ] Refresh Status button updates all accounts
- [ ] Connect button opens OAuth popup
- [ ] Popup shows correct Google login
- [ ] Token file created after successful auth
- [ ] Account shows as connected after auth
- [ ] Correct email address displayed
- [ ] Reconnect button triggers re-authentication
- [ ] Disconnect button shows confirmation dialog
- [ ] Disconnect removes token file
- [ ] Account shows as disconnected after disconnect
- [ ] Warning banner appears if wrong email connected

### API Testing
```powershell
# Test status endpoint
python test_settings_endpoint.py

# Test manual authentication
python -c "from tools.gmail_tools import authenticate_gmail; authenticate_gmail('alice')"

# Verify token exists
Test-Path tokens/token_alice.json
```

## Summary

The Settings page provides a centralized, user-friendly interface for managing all Gmail account connections. It eliminates the need to run command-line scripts for authentication and gives real-time visibility into connection status. The clean UI matches the rest of the dashboard and follows best practices for OAuth flows and user experience.
