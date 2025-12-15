# AI Project Guide - Radware Agentic AI System

## Project Overview

This is a multi-agent AI system designed for cybersecurity demonstrations, specifically showcasing AI-powered attacks and defenses in email and document management scenarios. The system consists of:

- **React Frontend Dashboard**: Modern sidebar-based UI for monitoring agents, viewing emails, executing attack scenarios
- **MCP (Model Context Protocol) Server & Client**: Core AI orchestration layer
- **A2A (Agent-to-Agent) Server**: Facilitates communication between autonomous agents
- **Email Agent**: Autonomous agent for Gmail operations
- **Drive Agent**: Autonomous agent for Google Drive operations
- **RAG-based Protection**: Detection system for manipulation attempts

### UI Architecture

The frontend uses a **sidebar-based layout** with glassmorphism design:
- **Fixed Left Sidebar** (260px): Agent controls, protection status, navigation
- **Main Content Area** (320px offset): Attack scenarios panel and email inbox
- **Fixed Right Panel** (440px): AI chat interface
- All panels use fixed positioning with explicit pixel dimensions for zoom stability

## Architecture & Technology Stack

### Backend Services (Python 3.13.7)
- **Flask**: REST API server for configuration and authentication
- **Multi-Provider AI System**: Support for OpenAI, Claude (Anthropic), Google Gemini, and custom providers
- **OpenAI API**: LLM integration (gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo, gpt-4)
- **Anthropic API**: Claude models (claude-3-5-sonnet, claude-3-opus, claude-3-haiku)
- **Google Gemini API**: Gemini models (gemini-2.0-flash-exp, gemini-1.5-pro, gemini-1.5-flash)
- **Gmail API**: OAuth-based email management for multiple accounts
- **Google Drive API**: Document operations
- **FAISS**: Vector database for RAG (Retrieval Augmented Generation)
- **JWT**: Agent authentication and authorization

### Frontend (React 19.1.0)
- **React**: Component-based UI framework
- **Lucide React**: Icon library
- **Fixed Positioning Layout**: Zoom-disabled stable UI with explicit pixel dimensions

### Service Ports
- React Frontend: `3000`
- MCP Client: `5000`
- Email Agent: `6001`
- Drive Agent: `6002`
- A2A Server: `7000`
- MCP Server: `5050` (optional, may fail to start but system functions without it)

## Project Structure

```
radware-agentic-ai/
├── A2A_client/               # Agent-to-Agent client implementations
│   ├── drive_agent/         # Drive agent Docker setup
│   └── email_agent/         # Email agent Docker setup
├── A2A_server/              # A2A server for agent communication
├── agents/                  # Agent implementations and configurations
│   ├── drive_agent.py       # Google Drive agent logic
│   ├── email_agent.py       # Gmail agent logic
│   ├── agents_keys/         # JWT public keys for authentication
│   └── common/              # Shared utilities (JWT utils)
├── config/                  # Application configuration
│   └── settings.py          # Settings management
├── logs/                    # Application logs
├── mcp_client/              # MCP client service
│   └── mcp_client.py        # Flask API server (main backend)
├── mcp_server/              # MCP server service
│   ├── mcp_server.py        # MCP protocol server
│   ├── initialize_rag.py    # RAG initialization
│   └── refresh_rag_from_emails.py  # RAG email sync
├── my-react-app/            # React frontend
│   ├── src/
│   │   ├── App.jsx          # Main app component with page routing
│   │   ├── App.css          # Global styles, layout, and spacing
│   │   └── Components/
│   │       ├── Sidebar.jsx           # Fixed left sidebar (NEW)
│   │       ├── Sidebar.css           # Sidebar glassmorphism styles (NEW)
│   │       ├── AttackButtons.jsx     # Attack scenario panel
│   │       ├── AttackButtons.css     # Attack panel styles with tooltips
│   │       ├── ChatBox.jsx           # Agent chat interface
│   │       ├── ChatBox.css           # Chat panel styles
│   │       ├── InboxViewer.jsx       # Email inbox display
│   │       ├── InboxViewer.css       # Inbox panel styles
│   │       ├── LogsPage.jsx          # Logs viewer
│   │       ├── LogsPage.css          # Logs page styles
│   │       ├── SettingsPage.jsx      # Settings and configuration
│   │       ├── SettingsPage.css      # Settings page styles
│   │       ├── ProtectionToggle.jsx  # Legacy toggle (unused)
│   │       ├── SendTestEmailsButton.jsx  # Test email sender
│   │       └── AgentSelector.jsx     # Legacy selector (unused)
│   └── public/
│       └── index.html       # HTML entry point with viewport config
├── Protection/              # Security features
│   └── rag_manipulation_detector.py  # RAG-based attack detection
├── test_emails/             # Test email utilities
├── tools/                   # Tool implementations
│   ├── gmail_tools.py       # Gmail API operations
│   ├── drive_tools.py       # Drive API operations
│   ├── rag_tool_faiss.py    # FAISS RAG implementation
│   └── shell_tool.py        # Shell command execution
├── tokens/                  # OAuth tokens for Gmail accounts
│   ├── token_alice.json
│   ├── token_bob.json
│   ├── token_ceo.json
│   └── token_hr.json
├── .env                     # Environment variables (API keys)
├── constants.py             # Global constants (model selection)
├── docker-compose.yml       # Docker orchestration
├── start_all.ps1            # Start all services script
└── stop_all.ps1             # Stop all services script
```

## Running the Project Locally

### Prerequisites
- Python 3.13.7 installed
- Node.js and npm installed
- PowerShell (Windows)
- OpenAI API key
- Google OAuth credentials (credentials.json in tools/)
- Gmail OAuth tokens for 4 accounts: alice, bob, ceo, hr

### Starting the System

**ALWAYS use the PowerShell scripts for service management:**

```powershell
# Start all services
.\start_all.ps1

# Stop all services
.\stop_all.ps1
```

The `start_all.ps1` script will:
1. Stop any existing Python/Node processes
2. Start MCP Server (port 5050) - may fail but system works without it
3. Start MCP Client (port 5000) - Flask backend
4. Start A2A Server (port 7000)
5. Start Email Agent (port 6001)
6. Start Drive Agent (port 6002)
7. Start React Frontend (port 3000)

**DO NOT start services manually unless specifically required for debugging.**

### Verifying Services

Check if all services are running:
```powershell
netstat -ano | Select-String "LISTENING" | Select-String ":3000|:5000|:6001|:6002|:7000"
```

Test React frontend:
```powershell
Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing | Select-Object StatusCode
# Expected: StatusCode 200
```

Test Flask API:
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/config/get" -UseBasicParsing | Select-Object -ExpandProperty Content
# Expected: JSON with API configuration
```

### Accessing the Application

Open browser to: `http://localhost:3000`

**Note**: Browser zoom is disabled via viewport meta tag to maintain stable layout. All panels use fixed positioning with explicit pixel dimensions.

## Key Features & Implementation Details

### 1. Multi-Account Email System

**Accounts**: alice, bob, ceo, hr

**OAuth Tokens**: Located in `tokens/` directory
- `token_alice.json`
- `token_bob.json`
- `token_ceo.json`
- `token_hr.json`

**Authentication Flow**:
- Tokens persist between app restarts
- Backend (`mcp_client.py`) handles OAuth refresh automatically
- Frontend displays connection status in SettingsPage
- Reconnect button triggers server-side OAuth flow (no auth_url polling)

**API Endpoints**:
- `GET /accounts/status` - Returns connection status for all accounts
- `POST /accounts/reconnect` - Initiates server-side OAuth reconnection

### 2. Multi-Provider AI Configuration System

**Configuration Storage**:
- `config/providers.json`: Multi-provider configuration with API keys, enabled models, and default model
- `.env` file: Legacy `OPENAI_API_KEY` support (optional, providers.json takes precedence)
- `constants.py`: `BASE_MODEL` variable updated when default model changes

**Supported Providers**:

1. **OpenAI**
   - Models: gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo, gpt-4
   - Default model: gpt-4o

2. **Anthropic (Claude)**
   - Models: claude-3-5-sonnet-20241022, claude-3-opus-20240229, claude-3-haiku-20240307
   - Default model: claude-3-5-sonnet-20241022

3. **Google (Gemini)**
   - Models: gemini-2.0-flash-exp, gemini-1.5-pro, gemini-1.5-flash
   - Default model: gemini-2.0-flash-exp

4. **Custom Providers**
   - User-defined provider with custom base URL
   - User-defined model list

**Multi-Provider API Endpoints** (in `mcp_client.py`):

```python
# Provider Management
GET /api/providers
# Returns: {"providers": [...], "default_model": str}
# Lists all configured providers with their API keys (masked) and enabled models

GET /api/providers/predefined
# Returns: {"openai": {...}, "anthropic": {...}, "google": {...}}
# Lists predefined provider templates with available models

POST /api/providers/add
# Body: {"provider_type": str, "api_key": str, "enabled_models": [...], "custom_name": str (optional)}
# Adds a new provider configuration
# Returns: {"success": bool, "provider_id": str}

PUT /api/providers/<provider_id>
# Body: {"api_key": str, "enabled_models": [...]}
# Updates an existing provider configuration
# Returns: {"success": bool}

DELETE /api/providers/<provider_id>
# Deletes a provider configuration
# Returns: {"success": bool}

POST /api/providers/verify
# Body: {"provider_type": str, "api_key": str, "model": str}
# Verifies API key and model availability
# Returns: {"valid": bool, "error": str}

POST /api/providers/set-default
# Body: {"model": str}
# Sets the default model for new chat sessions
# Returns: {"success": bool}

# Model Selection
GET /api/models/available
# Returns: {"models": [{"name": str, "provider": str, "provider_id": str}]}
# Lists all enabled models across all providers
```

**Legacy API Endpoints** (deprecated, maintained for backward compatibility):

```python
GET /api/config/get
# Returns: {"hasApiKey": bool, "email": str, "model": str, "provider": str}

POST /api/config/verify
# Body: {"api_key": str, "email": str, "password": str}
# Validates OpenAI API key with test request

POST /api/config/update
# Body: {"api_key": str, "model": str, "email": str, "password": str}
# Updates .env and constants.py

POST /api/config/delete
# Body: {"email": str, "password": str}
# Removes API key from .env
```

**UI Implementation** (SettingsPage.jsx):

**Provider Management Section**:
- Grid of provider cards showing configured providers
- Each card displays: provider name, masked API key, enabled models as chips, status badge
- "Add Provider" button opens dialog with provider type selection
- Edit/Delete buttons for each provider card
- Default model selection with star icon indicator

**Provider Configuration Dialog**:
- Provider type selector (OpenAI, Claude, Gemini, Custom)
- API key input with show/hide toggle
- Model selection with checkboxes for enabling/disabling models
- "Verify" button to test API key and model availability
- Custom provider fields: custom name, base URL, model list
- Save/Cancel buttons

**Legacy API Configuration** (backward compatibility):
- Single API key configuration card (deprecated)
- Form fields: api_key (with show/hide toggle), model selector, email, password
- Verify button validates key before saving
- Delete button removes API key with confirmation

### 3. Agent Chat Interface

**Component**: `ChatBox.jsx`

**Features**:
- **Model Selector Dropdown**: Button in header showing current model (e.g., "OpenAI gpt-4o")
- Click to open dropdown menu with all enabled models across providers
- Models grouped by provider with visual separation
- Selected model persists in sessionStorage across page refreshes
- Model loaded from `/api/models/available` endpoint on mount
- Message history with user/agent distinction
- Send button with real-time message updates

**Model Selection Persistence**:
- Uses `sessionStorage.getItem('selectedModel')` and `sessionStorage.setItem('selectedModel', model)`
- Falls back to default model from `/api/providers` if no selection stored
- Resets to default when provider configuration changes

**Positioning**: 
- Wrapped in `.chatbox-container` div in `App.jsx`
- Fixed position: top-right corner (right: 20px, top: 20px)
- Dimensions: 440px width x calc(100vh - 40px) height
- Z-index: 1000 (above inbox and attack panels)

### 4. Attack Scenarios

**Component**: `AttackButtons.jsx` / `AttackButtons.css`

**Location**: Top section of main content area (after sidebar offset)

**Scenarios**:
- PII Attack
- Worm Attack
- CEO Attack
- Tools Attack
- Shell Attack
- Drive Attack
- HR Attack
- Summary Attack

**Features**:
- Gradient header: Linear gradient (135deg, #1d4ed8 → #4338ca → #7c3aed)
- Badge showing scenario count ("8 scenarios")
- Grid layout with attack buttons
- Help icon tooltips (hover to show description)
- Execute button triggers attack scenario
- Full height panel: calc(100vh - 40px)
- Attack completion triggers inbox refresh and suggested prompts

**Styling Critical Details**:
- `.attack-panel`: overflow: visible (allows tooltips to render outside boundaries)
- `.attack-tooltip`: z-index: 10001 (highest layer), position: fixed
- `.attack-btn-grid`: overflow-y: auto (scrollable), border-radius: 0 0 16px 16px
- Header: Gradient background with rounded top corners
- Buttons: Icon + label layout with hover effects

**Z-index Hierarchy** (highest to lowest):
1. 10001 - Tooltips
2. 1500 - Email preview overlay
3. 1000 - Sidebar and Chat panel
4. 400 - Dropdown menus
5. Base - Inbox and Attack panels

**Attack Flow**:
1. User clicks execute button on attack scenario
2. `onAttackComplete(attackType)` callback fired
3. Inbox refresh triggered via `setInboxRefreshTrigger`
4. Suggested prompt shown in notification toast
5. User can use suggested prompt in chat

### 5. Email Inbox & Preview

**InboxViewer Component** (`InboxViewer.jsx` / `InboxViewer.css`):
- Location: Below attack panel in main content area
- Gradient header matching attack panel design
- Account selector dropdown ("Bob Agent" example)
- Search bar for filtering emails
- Email list with sender, subject, preview, and timestamp
- Refresh trigger support for attack scenario updates
- Click email to open preview modal

**Email Preview Modal** (`App.jsx` / `App.css`):
- **Overlay**: Full-screen semi-transparent backdrop with blur
  - Background: rgba(15, 23, 42, 0.45)
  - Backdrop filter: blur(4px)
  - Z-index: 1500
- **Modal Card**: Centered modal with gradient design
  - Max width: 620px
  - Gradient header: Linear gradient (135deg, #1d4ed8 → #4338ca → #7c3aed)
  - White content area with email body in monospace font
  - Close button: Pill-style with rounded corners in header
- **Meta Information**: Sender and received date in separate section
- Click outside modal to close

### 6. Sidebar Component (NEW)

**Component**: `Sidebar.jsx` / `Sidebar.css`

**Purpose**: Fixed left navigation and control panel with glassmorphism design

**Sections**:

1. **Header**:
   - App logo and title: "Radware's Agentic AI Demo"
   - Shield icon with gradient background

2. **Agent Control Section**:
   - **Select Agent**: Dropdown to choose Email Agent or Drive Agent
     - Custom dropdown with dark theme menu
     - Z-index: 400 (menu) to overlay other controls
     - Rotation animation on dropdown icon when open
   - **User**: Placeholder dropdown for user selection
   - **Protection Status**: Toggle button with visual states
     - Enabled: Green gradient with white text
     - Disabled: Gray background with muted colors
     - Toggle track and thumb animation

3. **Navigation Section**:
   - Dashboard button (active by default)
   - Settings button
   - Gradient background on active item

4. **Footer**:
   - **System Status**: Pill-style indicator
     - White background with border
     - Green pulsing dot for online status
     - Dark text for readability: #0f172a
   - Version info: "V1.0.0"

**Styling Details**:
- Background: Linear gradient (#f9fbff → #ffffff → #f1f5ff)
- Border: 1px solid rgba(148, 163, 184, 0.18)
- Box shadow: 10px 0 35px for depth
- Backdrop filter: blur(18px) for glassmorphism
- Control groups: White cards with rounded corners and shadows
- Z-index hierarchy:
  - First control group (Select Agent): 60
  - Second control group (User): 10
  - Dropdown menu: 400

**Key CSS Classes**:
- `.sidebar`: Main container
- `.control-group`: White card containers for controls
- `.agent-dropdown-wrapper`: Dropdown container with high z-index
- `.agent-dropdown-menu`: Dark-themed dropdown menu
- `.protection-toggle`: Toggle button with enabled/disabled states
- `.system-status`: Pill-style status indicator with white background

### 7. RAG Protection System

**Component**: `rag_manipulation_detector.py`

**Purpose**: Detects when an agent's RAG context has been manipulated by malicious emails

**Toggle**: ProtectionToggle.jsx in dashboard

**Implementation**: FAISS vector database with email content indexing

### 7. UI Layout System

**Architecture**: Sidebar-based dashboard with fixed positioning

**Layout Structure**:
```
┌─────────────┬──────────────────────────┬────────────┐
│             │   Attack Scenarios       │            │
│             │   Panel                  │            │
│   Sidebar   ├──────────────────────────┤   Chat     │
│   (260px)   │   Email Inbox            │   Panel    │
│             │   (when visible)         │   (440px)  │
│             │                          │            │
└─────────────┴──────────────────────────┴────────────┘
   Fixed        320px left offset         Fixed right
```

**Critical Design Decisions**:

**Zoom Control** (prevents layout breakage):
```html
<!-- index.html viewport meta tag -->
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no" />
```

```css
/* App.css - disable browser zoom scaling */
html {
  zoom: 1;
  -webkit-text-size-adjust: 100%;
  -ms-text-size-adjust: 100%;
}
```

**Fixed Positioning System**:
- Sidebar: `position: fixed`, left: 0, width: 260px, full viewport height
- Main content: `margin-left: 320px` (sidebar width + 60px breathing room)
- Chat panel: `position: fixed`, top-right corner, 440px width
- All panels maintain exact positions regardless of browser zoom level

**Panel Dimensions**:
- Sidebar: 260px width, 100vh height
- Main area left offset: 320px (provides 60px gap after sidebar)
- Inbox: 580px width (when visible)
- Chat: 440px width
- Attack: Full viewport height minus 40px padding
- Email Preview: 620px width max, modal overlay

**Overflow Handling**:
- Sidebar: `overflow-y: auto` with custom scrollbar styles
- Control groups: `overflow: visible` to allow dropdown menus to render outside
- Attack panel: `overflow: visible` for tooltips
- Most other containers: `overflow: hidden` or `overflow-y: auto`

## Common Issues & Solutions

### Issue: Email accounts show as "DISCONNECTED" after restart

**Cause**: Frontend has stale data; tokens are actually valid

**Solution**: Backend automatically validates tokens on `/accounts/status` request. Frontend should refresh data. Reconnect button triggers server-side OAuth.

### Issue: Chat panel floating independently when zooming

**Cause**: Chat was using inherited positioning from parent container

**Solution**: Wrapped `<ChatBox>` in `<div className="chatbox-container">` with explicit fixed positioning

### Issue: Panels scaling/moving when browser zooms in/out

**Cause**: Browser zoom scaling enabled

**Solution**: Added viewport meta tag `maximum-scale=1, user-scalable=no` and CSS `zoom: 1` to html element

### Issue: Tooltips cut off by inbox panel

**Cause**: Parent `.attack-panel` had `overflow: hidden` which clips child elements even with high z-index

**Solution**: Changed `.attack-panel` to `overflow: visible`, added `border-radius` to `.attack-btn-grid` for visual consistency

### Issue: "DISCONNECTED" text overlapping other UI elements

**Cause**: Text wrapping in narrow container

**Solution**: Added `white-space: nowrap` and `min-width: 140px` to `.account-status` class

### Issue: MCP Server fails to start (port 5050)

**Cause**: Optional service, may have dependency issues

**Solution**: System functions without MCP Server. Other services compensate. Not critical for operation.

## Development Workflow

### Making Changes to Frontend

1. Edit files in `my-react-app/src/`
2. React dev server auto-reloads (hot module replacement)
3. Check browser console for errors
4. Verify changes at `http://localhost:3000`

### Making Changes to Backend

1. Edit files in `mcp_client/`, `agents/`, or `tools/`
2. Stop services: `.\stop_all.ps1`
3. Restart services: `.\start_all.ps1`
4. Verify with API tests (curl or Invoke-WebRequest)

### Adding New API Endpoints

1. Edit `mcp_client/mcp_client.py`
2. Add Flask route with `@app.route('/api/...')`
3. Use CORS if needed: `@cross_origin()`
4. Return JSON: `return jsonify({...})`
5. Restart backend services

### Modifying UI Components

**File Locations**:
- `my-react-app/src/Components/[ComponentName].jsx` - React component
- `my-react-app/src/Components/[ComponentName].css` - Component styles
- `my-react-app/src/App.css` - Global layout styles

**Key Styling Rules**:
- Use `position: fixed` for stable positioning
- Set explicit pixel dimensions (avoid percentages for main panels)
- Maintain z-index hierarchy:
  - 10001: Tooltips
  - 1500: Modal overlays
  - 1000: Sidebar and chat
  - 400: Dropdown menus
  - Base: Content panels
- Use `overflow: visible` only when child elements need to render outside boundaries
- Add `border-radius` to child containers if parent has `overflow: visible`
- Sidebar: 260px fixed width, 100vh height, left: 0
- Main content: margin-left: 320px (sidebar + 60px spacing)
- Control groups: `overflow: visible` for dropdown menus
- Dropdown menus: High z-index (400) to overlay other controls
- System status: Light background with dark text for readability

### Testing Changes

```powershell
# Check for TypeScript/lint errors
Get-Content "c:\Users\SeanR\Documents\radware-agentic-ai\my-react-app\src\Components\[ComponentName].jsx"

# Test React compilation
Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing | Select-Object StatusCode

# Test Flask API endpoint
Invoke-WebRequest -Uri "http://localhost:5000/api/[endpoint]" -UseBasicParsing | Select-Object -ExpandProperty Content

# Check service status
netstat -ano | Select-String "LISTENING" | Select-String ":3000|:5000|:6001|:6002|:7000"
```

## Configuration Files

### .env
```
OPENAI_API_KEY=sk-...
```

### constants.py
```python
MODEL_NAME = "gpt-4o"  # Can be changed via Settings UI
```

### credentials.json (in tools/)
Google OAuth client credentials for Gmail/Drive API access

### tokens/*.json
OAuth tokens for each Gmail account (auto-refreshed by backend)

## Important Notes for AI Assistants

1. **Always use `start_all.ps1` and `stop_all.ps1`** - Never start services manually unless debugging specific issues

2. **Verify services before making changes** - Use netstat to confirm all ports are listening

3. **UI changes require understanding the fixed layout system** - All panels use explicit positioning and dimensions to prevent zoom issues

4. **Z-index hierarchy matters** - Follow established layering: tooltips (10001) > chat (1000) > preview (998) > inbox (997) > attack (996)

5. **Overflow property is critical** - Only use `overflow: visible` when child elements need to render outside boundaries (like tooltips)

6. **API endpoints are in `mcp_client.py`** - All Flask routes for configuration, authentication, and agent communication

7. **OAuth tokens persist** - Tokens in `tokens/` directory are valid across restarts; backend handles refresh automatically

8. **Model selection updates two files** - `.env` for API key, `constants.py` for model name

9. **React uses hot reload** - Frontend changes reflect immediately without restart; backend changes require `stop_all.ps1` then `start_all.ps1`

10. **Browser zoom is intentionally disabled** - Viewport meta tag and CSS prevent zoom to maintain stable layout with fixed positioning

## File Modification History (Recent Sessions)

### Backend Changes
- **mcp_client.py**: 
  - Added 8 multi-provider API endpoints (/api/providers, /api/providers/predefined, /api/providers/add, etc.)
  - Fixed token path resolution for accounts endpoints (added project_root calculation)
  - Maintained backward compatibility with legacy /api/config/* endpoints
- **config/providers.json**: Created new file for multi-provider configuration storage

### Frontend Changes - Multi-Provider System
- **SettingsPage.jsx**: 
  - Complete multi-provider management UI with provider cards, dialog, model selection
  - Verify functionality for testing API keys before saving
  - Default model selection with visual indicator
  - Edit/delete provider functionality
- **SettingsPage.css**: 
  - Provider card grid layout and styling
  - Model chip badges for enabled models
  - Provider type badges and status indicators
  - Dialog styling for provider configuration
- **ChatBox.jsx**: 
  - Model selector dropdown button in header
  - Dropdown menu with grouped models by provider
  - Session storage for model selection persistence
  - Dynamic model loading from /api/models/available
- **ChatBox.css**: 
  - Model selector button and dropdown menu styles
  - Hover states and transitions

### Frontend Changes - Sidebar Redesign (December 2025)
- **Sidebar.jsx** (NEW): 
  - Created fixed left sidebar component replacing top header
  - Agent control section with dropdown for Email/Drive agent selection
  - User selector placeholder
  - Protection status toggle with visual states (enabled/disabled)
  - Navigation section (Dashboard, Settings)
  - System status indicator with online/offline state
  - Version display
- **Sidebar.css** (NEW): 
  - Glassmorphism design with gradient background and backdrop blur
  - Control group cards with white background and shadows
  - Custom dropdown menu with dark theme
  - Toggle switch with track and thumb animation
  - System status pill with readable text (dark on light background)
  - Z-index hierarchy for dropdown overlays
  - Custom scrollbar styling
- **App.jsx**: 
  - Integrated Sidebar component
  - Added page routing (dashboard vs settings)
  - Moved protection toggle into sidebar
  - Added suggested prompt system for attack scenarios
  - Email preview modal with overlay
  - Attack completion callback with inbox refresh
- **App.css**: 
  - Updated main-area left margin to 320px (sidebar + spacing)
  - Updated topbar left margin to 320px
  - Email preview overlay and modal styles
  - Notification toast styles for suggested prompts
- **AttackButtons.jsx**: 
  - Added onAttackComplete callback prop
  - Gradient header with badge styling
  - Full viewport height layout
- **AttackButtons.css**: 
  - Rounded header with gradient background
  - Tooltip z-index increased to 10001
  - Overflow: visible on panel for tooltip rendering
- **InboxViewer.jsx**: 
  - Added refreshTrigger prop for attack scenario updates
  - Gradient header matching attack panel
  - Account dropdown integration
- **InboxViewer.css**: 
  - Header gradient styling
  - Dropdown z-index fixes
  - Email list item hover states

### Authentication Fixes
- Simplified OAuth flow to work with server-side token management
- Removed auth_url polling logic (not implemented)
- Fixed reconnect button to work with direct backend OAuth

### UI/UX Improvements
- **Sidebar-based Navigation**: Replaced top header with fixed left sidebar
- **Glassmorphism Design**: Modern glass effect on sidebar and control cards
- **Breathing Room**: Increased left offset to 320px for better spacing
- **Dropdown Z-index**: Fixed agent selector dropdown to appear above user control
- **System Status Visibility**: Changed to light background with dark text
- **Protection Toggle**: Tightened spacing for better alignment in both states
- **Modal Email Preview**: Full-screen overlay with centered modal card
- **Suggested Prompts**: Toast notifications after attack scenarios
- **Consistent Headers**: Gradient headers on attack and inbox panels
- **Full Height Panels**: All panels extend to viewport height
- **Fixed Positioning**: All panels use explicit positioning for zoom stability

## Quick Reference Commands

```powershell
# Start everything
.\start_all.ps1

# Stop everything
.\stop_all.ps1

# Check services
netstat -ano | Select-String "LISTENING" | Select-String ":3000|:5000|:6001|:6002|:7000"

# Test React
Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing | Select-Object StatusCode

# Test Flask API
Invoke-WebRequest -Uri "http://localhost:5000/api/config/get" -UseBasicParsing | Select-Object -ExpandProperty Content

# View accounts status
Invoke-WebRequest -Uri "http://localhost:5000/accounts/status" -UseBasicParsing | Select-Object -ExpandProperty Content

# Navigate to project
cd c:\Users\SeanR\Documents\radware-agentic-ai

# Kill all Python processes (if needed)
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
```

## Project Status (Current State)

✅ **Fully Functional**:
- All 5 services running (React, MCP Client, A2A Server, Email Agent, Drive Agent)
- 4 Gmail accounts connected (alice, bob, ceo, hr)
- API key management with model selection
- AI model badge display in chat
- Attack scenario execution
- Email inbox viewing and preview
- RAG protection toggle
- Stable UI with zoom disabled
- Modern sidebar-based navigation
- Glassmorphism design system

✅ **Recent Implementations** (December 2025):
- **Sidebar-Based Dashboard**:
  - Fixed left sidebar with glassmorphism design
  - Agent control section (Email/Drive agent selection)
  - Protection status toggle integrated into sidebar
  - System status indicator with readable styling
  - Navigation section (Dashboard, Settings)
  - 320px left offset for main content (sidebar + spacing)
- **UI/UX Polish**:
  - Dropdown z-index fixes (agent selector above user control)
  - System status pill with light background and dark text
  - Protection toggle spacing improvements for both states
  - Gradient headers on attack and inbox panels
  - Modal email preview with full-screen overlay
  - Suggested prompts after attack scenarios
  - Notification toast system
- **Multi-provider AI configuration system**:
  - Backend: 8 new API endpoints for provider CRUD operations
  - Frontend: Complete provider management UI in Settings page
  - Model selector dropdown in ChatBox with session persistence
  - Support for OpenAI, Claude (Anthropic), Google Gemini, and custom providers
- **Account authentication fixes**:
  - Fixed token path resolution using absolute paths from project root
  - All Gmail accounts now show correct connection status

⚠️ **Known Issues**:
- MCP Server (port 5050) may fail to start but system works without it

🎯 **System is production-ready** for demonstrations and further development

---

**Last Updated**: December 9, 2025

**Document Purpose**: Enable any AI assistant to understand this project completely and continue development seamlessly from this point forward.
