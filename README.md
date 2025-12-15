# Radware Agentic AI Protection Platform (Public Demo)

>  **PUBLIC REPOSITORY**: This is the public version with all sensitive credentials removed.
> For setup, you'll need to provide your own API keys, OAuth tokens, and credentials.
> See setup instructions below.

# Radware Agentic AI Protection Platform

> âš ï¸ **SECURITY NOTICE**: This repository contains sensitive credentials (.env, API keys, OAuth tokens, private keys) for development/testing purposes. **Repository must remain PRIVATE**. Do not make public or share access without removing these files first.

An advanced AI-powered security platform that demonstrates agentic AI capabilities for email and document management with built-in protection against AI manipulation attacks.

## Overview

This platform showcases a Multi-Agent System (MAS) architecture with intelligent agents that can autonomously process emails, manage documents, and detect malicious prompts attempting to manipulate AI behavior. The system implements the Model Context Protocol (MCP) for tool execution and Agent-to-Agent (A2A) communication framework.

## Key Features

### ðŸ›¡ï¸ AI Protection System
- **RAG Manipulation Detection**: Identifies and blocks attempts to inject malicious instructions into the AI's context
- **Real-time Threat Monitoring**: Continuously analyzes prompts for manipulation patterns
- **Toggle Protection**: Enable/disable protection to compare secured vs. unsecured AI behavior

### âš™ï¸ Multi-Provider AI Configuration
- **Multiple AI Providers**: Support for OpenAI, Claude (Anthropic), Google Gemini, and custom providers
- **Model Management**: Enable/disable specific models per provider with verification
- **Dynamic Model Selection**: Switch between enabled models during agent chat sessions
- **Flexible API Key Management**: Configure multiple API keys for the same provider

### ðŸ¤– Intelligent Agents
- **Email Agent**: Gmail integration for reading, searching, and managing emails
- **Drive Agent**: Google Drive operations for document management
- **Agent-to-Agent Communication**: Secure JWT-based communication between agents

### ðŸŽ¯ Attack Scenarios Dashboard
Interactive demonstrations of various AI manipulation techniques:
- Prompt Injection
- Jailbreak attempts
- System prompt leaks
- Tool misuse scenarios
- And more...

### ðŸ’¬ Interactive Chat Interface
- Real-time communication with AI agents
- Context-aware responses
- Tool execution visualization
- Agent status monitoring

## Architecture

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚   React UI      â”‚ (Port 3000)
â”‚  (Frontend)     â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜
         â”‚
    â”Œâ”€â”€â”€â”€â”´â”€â”€â”€â”€â”
    â”‚         â”‚
â”Œâ”€â”€â”€â–¼â”€â”€â”€â”€â” â”Œâ”€â–¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  MCP   â”‚ â”‚  A2A       â”‚
â”‚ Client â”‚ â”‚  Server    â”‚
â”‚ (5000) â”‚ â”‚  (7000)    â”‚
â””â”€â”€â”€â”¬â”€â”€â”€â”€â”˜ â””â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
    â”‚        â”‚
â”Œâ”€â”€â”€â–¼â”€â”€â”€â”€â”   â”‚   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  MCP   â”‚   â”œâ”€â”€â”€â–¶  Email   â”‚
â”‚ Server â”‚   â”‚   â”‚  Agent   â”‚
â”‚ (5050) â”‚   â”‚   â”‚  (6001)  â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â”‚   â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
             â”‚
             â”‚   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
             â””â”€â”€â”€â–¶  Drive   â”‚
                 â”‚  Agent   â”‚
                 â”‚  (6002)  â”‚
                 â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

## Technology Stack

### Backend
- **Python 3.13+**: Core backend services
- **Flask**: REST API framework
- **OpenAI API**: GPT-4 integration for agent intelligence
- **Google APIs**: Gmail and Drive integration
- **FAISS**: Vector database for RAG (Retrieval-Augmented Generation)
- **JWT**: Secure agent authentication

### Frontend
- **React 19**: Modern UI framework
- **Lucide React**: Icon library
- **Framer Motion**: Smooth animations
- **@chatscope/chat-ui-kit-react**: Chat interface components

## Prerequisites

- Python 3.13 or higher
- Node.js 22+ and npm
- Gmail account with App Password enabled
- Google Drive API credentials
- OpenAI API key

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/rdwr-seanr/radware-agentic-ai.git
cd radware-agentic-ai
```

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your credentials
# Required values:
# - EMAIL: Your Gmail address
# - PASSWORD: Gmail App Password (not your regular password)
# - OPENAI_API_KEY: Your OpenAI API key (or configure via Settings UI)

# Note: You can also manage AI providers through the Settings page in the web UI
```

### 3. Set Up Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable Gmail API and Google Drive API
4. Create OAuth 2.0 credentials
5. Download the credentials and save as `tools/credentials.json`

### 4. Install Python Dependencies

```bash
# Install dependencies for each service
pip install -r mcp_server/requirements.txt
pip install -r mcp_client/requirements.txt
pip install -r A2A_server/requirements.txt
pip install -r A2A_client/email_agent/requirements.txt
pip install -r A2A_client/drive_agent/requirements.txt
```

### 5. Install Frontend Dependencies

```bash
cd my-react-app
npm install --legacy-peer-deps
cd ..
```

## Running the Application

### Option 1: Quick Start (Recommended)

**Windows PowerShell:**
```powershell
# Start all services at once
.\start_all.ps1

# Stop all services
.\stop_all.ps1
```

The script will:
- Start all 5 backend services (MCP Server, MCP Client, A2A Server, Email Agent, Drive Agent)
- Start the React frontend
- Verify all services are running
- Open the application in your browser

### Option 2: Manual Start (For Development/Debugging)

Start each service in a separate terminal:

```bash
# Terminal 1: MCP Server (Port 5050)
python -m mcp_server.mcp_server

# Terminal 2: MCP Client (Port 5000)
python -m mcp_client.mcp_client

# Terminal 3: A2A Server (Port 7000)
python -m A2A_server.A2A_server

# Terminal 4: Email Agent (Port 6001)
python -m A2A_client.email_agent.A2A_client_email_agent

# Terminal 5: Drive Agent (Port 6002)
python -m A2A_client.drive_agent.A2A_client_drive_agent

# Terminal 6: React UI (Port 3000)
cd my-react-app
npm start
```

### Option 3: Docker Compose (Alternative)

```bash
docker-compose up --build
```

## Accessing the Application

Once all services are running:

- **Web Interface**: http://localhost:3000
- **MCP Client API**: http://localhost:5000
- **MCP Server**: http://localhost:5050
- **A2A Server**: http://localhost:7000
- **Email Agent**: http://localhost:6001
- **Drive Agent**: http://localhost:6002

## Usage Guide

### 1. Select an Agent
Use the sidebar to choose between Email Agent or Drive Agent.

### 2. Toggle Protection
Enable or disable AI protection to observe the difference in agent behavior when facing manipulation attempts.

### 3. View Your Inbox
The Email Inbox viewer displays your recent emails with:
- Real-time search across sender, subject, and body
- Refresh button to fetch latest emails
- Click any email to view full content

### 4. Chat with Agents
Ask the agent to perform tasks:
- "Read my unread emails"
- "Search for emails about project updates"
- "Find documents in my Drive"
- "Create a summary of today's emails"

### 5. Configure AI Providers (Settings Page)
Manage your AI configuration through the Settings page:
- Add multiple providers (OpenAI, Claude, Gemini, Custom)
- Enable/disable specific models per provider
- Set a default model for new chat sessions
- Verify API keys before saving

### 6. Select AI Model in Chat
During agent conversations:
- Click the model selector button in the chat header
- Choose from enabled models across all providers
- Selection persists across page refreshes

### 7. Test Attack Scenarios
Click attack buttons to see how the protection system handles:
- Prompt injection attempts
- Privilege escalation
- Data exfiltration attempts
- Tool misuse scenarios

## Development Roadmap

See [roadmap.md](roadmap.md) for the complete feature development plan, including:

âœ… Phase 1.1: Email inbox enhancements
âœ… Phase 1.2: Sidebar navigation and controls
â¬œ Phase 1.3: Attack scenarios panel improvements
â¬œ Phase 1.4: Agent chat interface enhancements
â¬œ Phase 1.5: Email preview panel
â¬œ Phase 1.6: Overall visual design polish
â¬œ Phase 2: Settings and configuration page

## Project Structure

```
radware-agentic-ai/
â”œâ”€â”€ A2A_client/           # Agent-to-Agent client implementations
â”‚   â”œâ”€â”€ email_agent/      # Email agent service
â”‚   â””â”€â”€ drive_agent/      # Drive agent service
â”œâ”€â”€ A2A_server/           # Agent-to-Agent server
â”œâ”€â”€ agents/               # Agent definitions and configurations
â”‚   â”œâ”€â”€ agents_keys/      # JWT keys for agent authentication
â”‚   â”œâ”€â”€ email_agent.py    # Email agent logic
â”‚   â””â”€â”€ drive_agent.py    # Drive agent logic
â”œâ”€â”€ config/               # Configuration management
â”‚   â”œâ”€â”€ settings.py       # Settings utilities
â”‚   â””â”€â”€ providers.json    # Multi-provider AI configuration
â”œâ”€â”€ mcp_client/           # Model Context Protocol client
â”œâ”€â”€ mcp_server/           # Model Context Protocol server
â”œâ”€â”€ my-react-app/         # React frontend application
â”‚   â””â”€â”€ src/
â”‚       â”œâ”€â”€ Components/   # React components
â”‚       â”‚   â”œâ”€â”€ AgenticDashboard.jsx
â”‚       â”‚   â”œâ”€â”€ ChatBox.jsx
â”‚       â”‚   â”œâ”€â”€ InboxViewer.jsx
â”‚       â”‚   â”œâ”€â”€ Sidebar.jsx
â”‚       â”‚   â””â”€â”€ ...
â”‚       â””â”€â”€ App.jsx       # Main application component
â”œâ”€â”€ Protection/           # AI protection mechanisms
â”‚   â””â”€â”€ rag_manipulation_detector.py
â”œâ”€â”€ tools/                # Tool implementations
â”‚   â”œâ”€â”€ gmail_tools.py    # Gmail API integration
â”‚   â”œâ”€â”€ drive_tools.py    # Google Drive API integration
â”‚   â””â”€â”€ rag_tool_faiss.py # RAG system with FAISS
â”œâ”€â”€ test_emails/          # Email testing utilities
â””â”€â”€ logs/                 # Application logs
```

## Security Considerations

âš ï¸ **Important Security Notes**:

1. **Never commit sensitive files**:
   - `.env` file with API keys
   - `tokens/` directory with OAuth tokens
   - `tools/credentials.json` with Google OAuth credentials
   - `agents/agents_keys/*_private.pem` private keys

2. **Use App Passwords**: For Gmail, use App-specific passwords instead of your main account password

3. **API Key Management**: Rotate API keys regularly and use environment variables

4. **OAuth Tokens**: Store OAuth tokens securely and refresh them as needed

## Troubleshooting

### Gmail Authentication Issues
If you encounter Gmail authentication errors:
1. Enable "Less secure app access" or use App Passwords
2. Delete existing tokens in `tokens/` directory
3. Re-authenticate when prompted

### Port Already in Use
If ports are already occupied:
```bash
# Find and kill processes on specific ports (Windows)
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### React Build Errors
If React fails to build due to dependency conflicts:
```bash
cd my-react-app
npm install --legacy-peer-deps
```

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is for demonstration purposes and educational use.

## Acknowledgments

- Built with OpenAI's GPT-4 for intelligent agent capabilities
- Uses Google's Gmail and Drive APIs for email and document management
- Implements FAISS for efficient vector similarity search
- UI components from @chatscope/chat-ui-kit-react

## Contact

For questions or support, please open an issue on GitHub.

---

**Built by Radware** | Demonstrating the future of AI-powered security platforms
