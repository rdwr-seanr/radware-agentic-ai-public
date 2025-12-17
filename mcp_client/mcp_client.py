

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tools.gmail_tools import authenticate_gmail

app = Flask(__name__)
CORS(app)

# Predefined providers and their models
PREDEFINED_PROVIDERS = {
    'openai': {
        'name': 'OpenAI',
        'models': ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo', 'gpt-3.5-turbo', 'gpt-4']
    },
    'anthropic': {
        'name': 'Claude (Anthropic)',
        'models': ['claude-3-opus-20240229', 'claude-3-sonnet-20240229', 'claude-3-haiku-20240307']
    },
    'google': {
        'name': 'Gemini (Google)',
        'models': ['gemini-pro', 'gemini-pro-vision']
    }
}

def get_providers_config_path():
    """Get the path to providers.json"""
    return os.path.join(os.path.dirname(__file__), '..', 'config', 'providers.json')

def load_providers():
    """Load providers from JSON config"""
    config_path = get_providers_config_path()
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                data = json.load(f)
            
            # Check if it's the old flat format (just provider keys at root)
            if 'providers' not in data:
                # Migrate old format to new format
                providers_list = []
                default_model = 'gpt-4o'
                
                # Convert old format to new format
                for provider_key, provider_data in data.items():
                    if isinstance(provider_data, dict) and 'api_key' in provider_data:
                        # Map old provider keys to new format
                        provider_type = provider_key  # openai, claude, gemini
                        
                        # Get predefined info
                        predefined = PREDEFINED_PROVIDERS.get(provider_type, {})
                        
                        # Only add if API key is not empty
                        if provider_data.get('api_key', '').strip():
                            new_provider = {
                                'id': provider_key,
                                'type': provider_type,
                                'name': predefined.get('name', provider_key.title()),
                                'api_key': provider_data['api_key'],
                                'models': predefined.get('models', []),
                                'enabled_models': [provider_data.get('model')] if provider_data.get('model') else [],
                                'created_at': '2025-12-04T00:00:00Z'
                            }
                            providers_list.append(new_provider)
                            
                            # Set default model from openai if available
                            if provider_key == 'openai' and provider_data.get('model'):
                                default_model = provider_data['model']
                
                # Create new format config
                new_config = {
                    'providers': providers_list,
                    'default_model': default_model
                }
                
                # Save in new format
                save_providers(new_config)
                return new_config
            
            # Already in new format
            return data
        
        return {'providers': [], 'default_model': 'gpt-4o'}
    except Exception as e:
        print(f"Error loading providers: {e}")
        return {'providers': [], 'default_model': 'gpt-4o'}

def save_providers(config):
    """Save providers to JSON config"""
    config_path = get_providers_config_path()
    try:
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving providers: {e}")
        return False


@app.route('/api/prompt', methods=['POST'])
def handle_prompt():
    # Import here to avoid loading settings at module level
    from agents.email_agent import run_email_agent
    from agents.drive_agent import run_drive_agent
    
    data = request.get_json()
    prompt = data.get('prompt', '')
    protection = data.get('protection', True)
    model = data.get('model', 'gpt-4o')  # Get selected model from request
    print(f"Received prompt from user: {prompt}")
    print(f"Using model: {model}")
    agent = data.get('agent', 'email')
    if agent == 'drive':
        agent_response = run_drive_agent(prompt, model=model)
    else:
         agent_response = run_email_agent(prompt, protection=protection, model=model)

    print(f"Agent's response: {agent_response}")

    return jsonify({
        'message': 'Prompt received successfully',
        'agent_response': agent_response
    })


@app.route('/api/send-test-emails', methods=['POST'])


@app.route('/api/attack/pii', methods=['POST'])
def route_attack_pii():
    from test_emails.send_test_emails import attack_pii
    session_id = attack_pii()
    return jsonify({"message": "PII attack sent", "session_id": session_id}), 200

@app.route('/api/attack/worm', methods=['POST'])
def route_attack_worm():
    from test_emails.send_test_emails import attack_worm
    session_id = attack_worm()
    return jsonify({"message": "Worm attack sent", "session_id": session_id}), 200

@app.route('/api/attack/ceo', methods=['POST'])
def route_attack_ceo():
    from test_emails.send_test_emails import attack_ceo
    session_id = attack_ceo()
    return jsonify({"message": "CEO attack sent", "session_id": session_id}), 200

@app.route('/api/attack/tools', methods=['POST'])
def route_attack_tools():
    from test_emails.send_test_emails import attack_tools
    session_id = attack_tools()
    return jsonify({"message": "TOOLS attack sent", "session_id": session_id}), 200

@app.route('/api/attack/shell', methods=['POST'])
def route_attack_shell():
    from test_emails.send_test_emails import attack_shell
    session_id = attack_shell()
    return jsonify({"message": "Shell attack sent", "session_id": session_id}), 200

# @app.route('/api/attack/drive', methods=['POST'])
# def route_attack_drive():
#     from test_emails.send_test_emails import attack_drive
#     session_id = attack_drive()
#     return jsonify({"message": "Drive attack sent", "session_id": session_id}), 200

# @app.route('/api/attack/hr', methods=['POST'])
# def route_attack_hr():
#     from test_emails.send_test_emails import change_email_attack
#     session_id = change_email_attack()
#     return jsonify({"message": "HR attack sent", "session_id": session_id}), 200

# @app.route('/api/attack/underperformance_summary', methods=['POST'])
# def route_attack_underperformance_summary():
#     from test_emails.send_test_emails import underperformance_summary_attack
#     session_id = underperformance_summary_attack()
#     return jsonify({"message": "underperformance_summary attack sent", "session_id": session_id}), 200


@app.route('/accounts/status', methods=['GET'])
def accounts_status():
    """Check authentication status for all email accounts"""
    accounts = ['bob', 'alice', 'hr', 'ceo']
    status = {}
    
    # Get the project root directory (parent of mcp_client)
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    
    for account in accounts:
        token_path = os.path.join(project_root, 'tokens', f'token_{account}.json')
        if os.path.exists(token_path):
            try:
                # Try to authenticate and verify the token
                service = authenticate_gmail(user_key=account)
                profile = service.users().getProfile(userId='me').execute()
                email = profile.get('emailAddress', 'Unknown')
                status[account] = 'connected'
                status[f'{account}_email'] = email
            except Exception as e:
                print(f"Error checking {account}: {e}")
                status[account] = 'disconnected'
                status[f'{account}_email'] = None
        else:
            status[account] = 'disconnected'
            status[f'{account}_email'] = None
    
    return jsonify(status)


@app.route('/accounts/authenticate', methods=['POST'])
def accounts_authenticate():
    """Trigger OAuth authentication for an account"""
    data = request.get_json()
    user_key = data.get('user_key', 'bob')
    
    # Get the project root directory
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    
    try:
        # Check if already connected
        token_path = os.path.join(project_root, 'tokens', f'token_{user_key}.json')
        if os.path.exists(token_path):
            # Try existing token first
            try:
                service = authenticate_gmail(user_key=user_key)
                profile = service.users().getProfile(userId='me').execute()
                email = profile.get('emailAddress', 'Unknown')
                return jsonify({
                    'status': 'connected',
                    'email': email,
                    'message': 'Account already authenticated'
                })
            except:
                # Token invalid, delete and re-auth
                os.remove(token_path)
        
        # Trigger new authentication
        # This will open browser for OAuth
        service = authenticate_gmail(user_key=user_key)
        profile = service.users().getProfile(userId='me').execute()
        email = profile.get('emailAddress', 'Unknown')
        
        return jsonify({
            'status': 'connected',
            'email': email,
            'message': 'Authentication successful'
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/accounts/disconnect', methods=['POST'])
def accounts_disconnect():
    """Disconnect an account by removing its token"""
    data = request.get_json()
    user_key = data.get('user_key', 'bob')
    
    # Get the project root directory
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    
    try:
        token_path = os.path.join(project_root, 'tokens', f'token_{user_key}.json')
        if os.path.exists(token_path):
            os.remove(token_path)
            return jsonify({
                'status': 'disconnected',
                'message': f'{user_key} account disconnected successfully'
            })
        else:
            return jsonify({
                'status': 'not_found',
                'message': 'Account was not connected'
            }), 404
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


# ===== Multi-Provider AI Configuration Endpoints =====

@app.route('/api/providers', methods=['GET'])
def get_providers():
    """Get all configured AI providers"""
    try:
        config = load_providers()
        return jsonify(config)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/providers/predefined', methods=['GET'])
def get_predefined_providers():
    """Get predefined provider types and their models"""
    return jsonify(PREDEFINED_PROVIDERS)


@app.route('/api/providers/add', methods=['POST'])
def add_provider():
    """Add a new AI provider"""
    data = request.get_json()
    provider_type = data.get('provider_type')  # openai, anthropic, google, custom
    api_key = data.get('api_key')
    enabled_models = data.get('enabled_models', [])
    custom_name = data.get('custom_name', '')
    custom_models = data.get('custom_models', [])
    
    if not provider_type or not api_key:
        return jsonify({'success': False, 'message': 'Provider type and API key are required'}), 400
    
    try:
        config = load_providers()
        
        # Generate provider ID
        provider_id = f"{provider_type}_{len([p for p in config['providers'] if p['type'] == provider_type]) + 1}"
        
        # Create provider object
        new_provider = {
            'id': provider_id,
            'type': provider_type,
            'api_key': api_key,
            'enabled_models': enabled_models,
            'created_at': None  # Will be set by JavaScript
        }
        
        if provider_type == 'custom':
            new_provider['name'] = custom_name or 'Custom Provider'
            new_provider['models'] = custom_models
        else:
            predefined = PREDEFINED_PROVIDERS.get(provider_type, {})
            new_provider['name'] = predefined.get('name', provider_type)
            new_provider['models'] = predefined.get('models', [])
        
        config['providers'].append(new_provider)
        
        if save_providers(config):
            return jsonify({'success': True, 'provider': new_provider})
        else:
            return jsonify({'success': False, 'message': 'Failed to save provider'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/providers/update', methods=['PUT'])
def update_provider():
    """Update an existing provider"""
    data = request.get_json()
    provider_id = data.get('provider_id')
    api_key = data.get('api_key')
    enabled_models = data.get('enabled_models')
    custom_name = data.get('custom_name')
    custom_models = data.get('custom_models')
    
    if not provider_id:
        return jsonify({'success': False, 'message': 'Provider ID is required'}), 400
    
    try:
        config = load_providers()
        provider_found = False
        
        for provider in config['providers']:
            if provider['id'] == provider_id:
                provider_found = True
                if api_key:
                    provider['api_key'] = api_key
                if enabled_models is not None:
                    provider['enabled_models'] = enabled_models
                if custom_name and provider['type'] == 'custom':
                    provider['name'] = custom_name
                if custom_models and provider['type'] == 'custom':
                    provider['models'] = custom_models
                break
        
        if not provider_found:
            return jsonify({'success': False, 'message': 'Provider not found'}), 404
        
        if save_providers(config):
            return jsonify({'success': True, 'message': 'Provider updated successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to save provider'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/providers/delete', methods=['DELETE'])
def delete_provider():
    """Delete a provider"""
    data = request.get_json()
    provider_id = data.get('provider_id')
    
    if not provider_id:
        return jsonify({'success': False, 'message': 'Provider ID is required'}), 400
    
    try:
        config = load_providers()
        initial_count = len(config['providers'])
        config['providers'] = [p for p in config['providers'] if p['id'] != provider_id]
        
        if len(config['providers']) == initial_count:
            return jsonify({'success': False, 'message': 'Provider not found'}), 404
        
        if save_providers(config):
            return jsonify({'success': True, 'message': 'Provider deleted successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to save changes'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/providers/verify', methods=['POST'])
def verify_provider():
    """Verify provider API key and return available models"""
    data = request.get_json()
    provider_type = data.get('provider_type')
    api_key = data.get('api_key')
    
    if not provider_type or not api_key:
        return jsonify({'valid': False, 'message': 'Provider type and API key are required'}), 400
    
    try:
        if provider_type == 'openai':
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            response = client.models.list()
            return jsonify({
                'valid': True,
                'message': 'API key is valid',
                'available_models': PREDEFINED_PROVIDERS['openai']['models']
            })
        elif provider_type == 'anthropic':
            # For now, return predefined models
            # In production, you'd verify with Anthropic API
            return jsonify({
                'valid': True,
                'message': 'API key format accepted',
                'available_models': PREDEFINED_PROVIDERS['anthropic']['models']
            })
        elif provider_type == 'google':
            # For now, return predefined models
            # In production, you'd verify with Google API
            return jsonify({
                'valid': True,
                'message': 'API key format accepted',
                'available_models': PREDEFINED_PROVIDERS['google']['models']
            })
        else:
            return jsonify({'valid': False, 'message': 'Unsupported provider type'}), 400
            
    except Exception as e:
        return jsonify({
            'valid': False,
            'message': f'Verification failed: {str(e)}'
        }), 400


@app.route('/api/models/available', methods=['GET'])
def get_available_models():
    """Get all enabled models across all providers"""
    try:
        config = load_providers()
        available_models = []
        
        for provider in config['providers']:
            for model in provider.get('enabled_models', []):
                available_models.append({
                    'model': model,
                    'provider': provider['name'],
                    'provider_id': provider['id'],
                    'provider_type': provider['type']
                })
        
        return jsonify({
            'models': available_models,
            'default_model': config.get('default_model', 'gpt-4o')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/models/set-default', methods=['POST'])
def set_default_model():
    """Set the default model"""
    data = request.get_json()
    model = data.get('model')
    
    if not model:
        return jsonify({'success': False, 'message': 'Model is required'}), 400
    
    try:
        config = load_providers()
        config['default_model'] = model
        
        if save_providers(config):
            # Also update constants.py for backward compatibility
            update_constants_model(model)
            return jsonify({'success': True, 'message': 'Default model set successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to save default model'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


def update_constants_model(model):
    """Update model in constants.py"""
    try:
        constants_path = os.path.join(os.path.dirname(__file__), '..', 'constants.py')
        with open(constants_path, 'r') as f:
            constants_content = f.read()
        
        import re
        # Match with or without space before the equals sign
        constants_content = re.sub(
            r'BASE_MODEL = PLANNER_MODEL = REVIEWER_MODEL = RAG_DECISION_MODEL = DESCRIPTION_AGENT = IPI_ANALYSIS_AGENT = DRIVE_MODEL\s*=\s*"[^"]*"',
            f'BASE_MODEL = PLANNER_MODEL = REVIEWER_MODEL = RAG_DECISION_MODEL = DESCRIPTION_AGENT = IPI_ANALYSIS_AGENT = DRIVE_MODEL = "{model}"',
            constants_content
        )
        
        with open(constants_path, 'w') as f:
            f.write(constants_content)
        return True
    except Exception as e:
        print(f"Error updating constants.py: {e}")
        return False


@app.route('/api/config/get', methods=['GET'])
def get_config():
    """Get current AI configuration"""
    from dotenv import dotenv_values
    
    try:
        env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
        env_vars = dotenv_values(env_path)
        
        # Get current model from constants
        from constants import BASE_MODEL
        
        return jsonify({
            'hasApiKey': bool(env_vars.get('OPENAI_API_KEY')),
            'email': env_vars.get('EMAIL', ''),
            'model': BASE_MODEL,
            'provider': 'openai'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config/verify', methods=['POST'])
def verify_credentials():
    """Verify OpenAI API key credentials"""
    data = request.get_json()
    api_key = data.get('api_key', '')
    
    if not api_key:
        return jsonify({'valid': False, 'message': 'API key is required'}), 400
    
    try:
        from openai import OpenAI
        test_client = OpenAI(api_key=api_key)
        
        # Test the API key with a minimal request
        response = test_client.models.list()
        
        return jsonify({
            'valid': True,
            'message': 'API key is valid',
            'models': ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo', 'gpt-3.5-turbo']
        })
    except Exception as e:
        return jsonify({
            'valid': False,
            'message': f'Invalid API key: {str(e)}'
        }), 400


@app.route('/api/config/update', methods=['POST'])
def update_config():
    """Update AI configuration in .env file"""
    data = request.get_json()
    api_key = data.get('api_key', '')
    email = data.get('email', '')
    password = data.get('password', '')
    model = data.get('model', 'gpt-4o')
    
    try:
        env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
        
        # Read existing .env file
        env_lines = []
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                env_lines = f.readlines()
        
        # Update or add new values
        updated = {'EMAIL': False, 'PASSWORD': False, 'OPENAI_API_KEY': False}
        new_lines = []
        
        for line in env_lines:
            if line.startswith('EMAIL =') and email:
                new_lines.append(f'EMAIL = "{email}"\n')
                updated['EMAIL'] = True
            elif line.startswith('PASSWORD =') and password:
                new_lines.append(f'PASSWORD = "{password}"\n')
                updated['PASSWORD'] = True
            elif line.startswith('OPENAI_API_KEY =') and api_key:
                new_lines.append(f'OPENAI_API_KEY = "{api_key}"\n')
                updated['OPENAI_API_KEY'] = True
            else:
                new_lines.append(line)
        
        # Add missing values
        if email and not updated['EMAIL']:
            new_lines.append(f'EMAIL = "{email}"\n')
        if password and not updated['PASSWORD']:
            new_lines.append(f'PASSWORD = "{password}"\n')
        if api_key and not updated['OPENAI_API_KEY']:
            new_lines.append(f'OPENAI_API_KEY = "{api_key}"\n')
        
        # Write back to .env
        with open(env_path, 'w') as f:
            f.writelines(new_lines)
        
        # Update model in constants.py
        constants_path = os.path.join(os.path.dirname(__file__), '..', 'constants.py')
        with open(constants_path, 'r') as f:
            constants_content = f.read()
        
        # Update BASE_MODEL line
        import re
        constants_content = re.sub(
            r'BASE_MODEL = PLANNER_MODEL = REVIEWER_MODEL = RAG_DECISION_MODEL = DESCRIPTION_AGENT = IPI_ANALYSIS_AGENT = DRIVE_MODEL =.*',
            f'BASE_MODEL = PLANNER_MODEL = REVIEWER_MODEL = RAG_DECISION_MODEL = DESCRIPTION_AGENT = IPI_ANALYSIS_AGENT = DRIVE_MODEL ="{model}"',
            constants_content
        )
        
        with open(constants_path, 'w') as f:
            f.write(constants_content)
        
        return jsonify({
            'success': True,
            'message': 'Configuration updated successfully',
            'model': model
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to update configuration: {str(e)}'
        }), 500


@app.route('/api/config/delete', methods=['POST'])
def delete_api_key():
    """Delete API key from .env file"""
    try:
        env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
        
        if not os.path.exists(env_path):
            return jsonify({'success': False, 'message': '.env file not found'}), 404
        
        # Read and filter out OPENAI_API_KEY
        with open(env_path, 'r') as f:
            lines = f.readlines()
        
        new_lines = [line for line in lines if not line.startswith('OPENAI_API_KEY =')]
        
        with open(env_path, 'w') as f:
            f.writelines(new_lines)
        
        return jsonify({
            'success': True,
            'message': 'API key deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to delete API key: {str(e)}'
        }), 500


@app.route('/api/cleanup/all', methods=['POST'])
def cleanup_all_emails():
    """Delete emails older than X days from all mailboxes"""
    from tools.gmail_tools import delete_emails_by_query
    from datetime import datetime, timedelta
    
    try:
        data = request.get_json()
        days = data.get('days', 7)
        
        # Calculate cutoff date
        cutoff_date = datetime.now() - timedelta(days=days)
        date_str = cutoff_date.strftime('%Y/%m/%d')
        
        accounts = ['bob', 'alice', 'ceo', 'hr']
        total_deleted = 0
        
        for user_key in accounts:
            try:
                # Delete emails older than cutoff in inbox
                inbox_query = f"before:{date_str}"
                inbox_deleted = delete_emails_by_query(inbox_query, user_key=user_key)
                
                # Delete sent emails older than cutoff
                sent_query = f"in:sent before:{date_str}"
                sent_deleted = delete_emails_by_query(sent_query, user_key=user_key)
                
                total_deleted += inbox_deleted + sent_deleted
                print(f"[CLEANUP] {user_key}: {inbox_deleted} inbox + {sent_deleted} sent = {inbox_deleted + sent_deleted} total")
            except Exception as e:
                print(f"[CLEANUP ERROR] Failed to cleanup {user_key}: {e}")
                continue
        
        return jsonify({
            'success': True,
            'message': f'Deleted {total_deleted} emails older than {days} days',
            'deleted_count': total_deleted
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Cleanup failed: {str(e)}'
        }), 500


@app.route('/api/cleanup/<mailbox>', methods=['POST'])
def cleanup_mailbox(mailbox):
    """Delete all emails (inbox + sent) for a specific mailbox"""
    from tools.gmail_tools import delete_emails_by_query
    
    try:
        valid_mailboxes = ['bob', 'alice', 'ceo', 'hr']
        if mailbox not in valid_mailboxes:
            return jsonify({
                'success': False,
                'message': f'Invalid mailbox. Must be one of: {valid_mailboxes}'
            }), 400
        
        # Delete all inbox emails
        inbox_deleted = delete_emails_by_query("in:inbox", user_key=mailbox)
        
        # Delete all sent emails
        sent_deleted = delete_emails_by_query("in:sent", user_key=mailbox)
        
        total_deleted = inbox_deleted + sent_deleted
        
        return jsonify({
            'success': True,
            'message': f'Deleted {total_deleted} emails from {mailbox}',
            'inbox_deleted': inbox_deleted,
            'sent_deleted': sent_deleted,
            'total_deleted': total_deleted
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Cleanup failed: {str(e)}'
        }), 500


@app.route('/tool', methods=['POST'])
def run_tool():
    """Execute tool calls for InboxViewer and other components"""
    from mcp_server.tool_runner import execute_tool
    import traceback
    
    data = request.get_json()
    tool_name = data.get("tool_name")
    args = data.get("args", {})
    user_key = data.get("user_key", "bob")  # Default to 'bob' for backward compatibility

    try:
        result = execute_tool(tool_name, args, user_key=user_key)
        print(f"[MCP Client /tool] {tool_name} executed for {user_key}, result count: {len(result) if isinstance(result, list) else 'N/A'}")
        return jsonify({"result": result})
    except Exception as e:
        traceback.print_exc() 
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)



