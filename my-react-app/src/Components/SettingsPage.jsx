import React, { useState, useEffect } from 'react';
import { Mail, CheckCircle, XCircle, RefreshCw, Info, Settings as SettingsIcon, Key, Trash2, Save, Eye, EyeOff } from 'lucide-react';
import './SettingsPage.css';

const SettingsPage = () => {
  const [accounts, setAccounts] = useState([
    { key: 'bob', label: 'Bob Agent', email: 'bob.agent.company@gmail.com', role: 'Main User', status: 'unknown' },
    { key: 'alice', label: 'Alice', email: 'alice.agent.company@gmail.com', role: 'Attacker', status: 'unknown' },
    { key: 'hr', label: 'HR Department', email: 'hr.agent.company@gmail.com', role: 'Support', status: 'unknown' },
    { key: 'ceo', label: 'CEO', email: 'ceo.agent.company@gmail.com', role: 'Executive', status: 'unknown' }
  ]);
  
  const [loading, setLoading] = useState(true);
  const [reconnecting, setReconnecting] = useState(null);
  const [showDisconnectConfirm, setShowDisconnectConfirm] = useState(null);
  const [cleanupDays, setCleanupDays] = useState(7);
  const [savingCleanupDays, setSavingCleanupDays] = useState(false);
  
  // Multi-Provider AI Configuration state
  const [providers, setProviders] = useState([]);
  const [defaultModel, setDefaultModel] = useState('gpt-4o');
  const [predefinedProviders, setPredefinedProviders] = useState({});
  const [showProviderDialog, setShowProviderDialog] = useState(false);
  const [editingProvider, setEditingProvider] = useState(null);
  const [showDeleteProviderConfirm, setShowDeleteProviderConfirm] = useState(null);
  const [providerForm, setProviderForm] = useState({
    provider_type: 'openai',
    api_key: '',
    enabled_models: [],
    custom_name: '',
    custom_models: []
  });
  const [showProviderApiKey, setShowProviderApiKey] = useState(false);
  const [providerLoading, setProviderLoading] = useState(false);
  const [providerError, setProviderError] = useState('');
  const [providerSuccess, setProviderSuccess] = useState('');
  const [availableModelsForProvider, setAvailableModelsForProvider] = useState([]);

  useEffect(() => {
    checkAccountsStatus();
    loadProviders();
    loadPredefinedProviders();
  }, []);

  const loadProviders = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/providers');
      const data = await response.json();
      setProviders(data.providers || []);
      setDefaultModel(data.default_model || 'gpt-4o');
    } catch (error) {
      console.error('Error loading providers:', error);
    }
  };

  const loadPredefinedProviders = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/providers/predefined');
      const data = await response.json();
      setPredefinedProviders(data);
    } catch (error) {
      console.error('Error loading predefined providers:', error);
    }
  };

  const handleOpenProviderDialog = (provider = null) => {
    if (provider) {
      // Editing existing provider
      setEditingProvider(provider);
      setProviderForm({
        provider_type: provider.type,
        api_key: '', // Don't prefill for security
        enabled_models: provider.enabled_models || [],
        custom_name: provider.name || '',
        custom_models: provider.type === 'custom' ? provider.models : []
      });
      setAvailableModelsForProvider(provider.models || []);
    } else {
      // Adding new provider
      setEditingProvider(null);
      setProviderForm({
        provider_type: 'openai',
        api_key: '',
        enabled_models: [],
        custom_name: '',
        custom_models: []
      });
      setAvailableModelsForProvider(predefinedProviders['openai']?.models || []);
    }
    setProviderError('');
    setProviderSuccess('');
    setShowProviderDialog(true);
  };

  const handleProviderTypeChange = (type) => {
    setProviderForm({
      ...providerForm,
      provider_type: type,
      enabled_models: [],
      custom_name: type === 'custom' ? providerForm.custom_name : '',
      custom_models: type === 'custom' ? providerForm.custom_models : []
    });
    if (type !== 'custom') {
      setAvailableModelsForProvider(predefinedProviders[type]?.models || []);
    } else {
      setAvailableModelsForProvider([]);
    }
  };

  const handleVerifyProvider = async () => {
    if (!providerForm.api_key) {
      setProviderError('Please enter an API key');
      return;
    }

    setProviderLoading(true);
    setProviderError('');

    try {
      const response = await fetch('http://localhost:5000/api/providers/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider_type: providerForm.provider_type,
          api_key: providerForm.api_key
        })
      });

      const data = await response.json();

      if (data.valid) {
        setProviderSuccess('API key verified successfully!');
        if (data.available_models) {
          setAvailableModelsForProvider(data.available_models);
        }
      } else {
        setProviderError(data.message || 'Invalid API key');
      }
    } catch (error) {
      setProviderError(`Verification failed: ${error.message}`);
    } finally {
      setProviderLoading(false);
    }
  };

  const handleToggleModel = (model) => {
    const current = providerForm.enabled_models;
    if (current.includes(model)) {
      setProviderForm({
        ...providerForm,
        enabled_models: current.filter(m => m !== model)
      });
    } else {
      setProviderForm({
        ...providerForm,
        enabled_models: [...current, model]
      });
    }
  };

  const handleProviderSubmit = async (e) => {
    e.preventDefault();
    
    if (!providerForm.api_key && !editingProvider) {
      setProviderError('API key is required');
      return;
    }

    if (providerForm.enabled_models.length === 0) {
      setProviderError('Please select at least one model');
      return;
    }

    setProviderLoading(true);
    setProviderError('');
    setProviderSuccess('');

    try {
      let response;
      if (editingProvider) {
        // Update existing provider
        const updateData = {
          provider_id: editingProvider.id,
          enabled_models: providerForm.enabled_models
        };
        if (providerForm.api_key) {
          updateData.api_key = providerForm.api_key;
        }
        if (providerForm.provider_type === 'custom') {
          updateData.custom_name = providerForm.custom_name;
          updateData.custom_models = providerForm.custom_models;
        }

        response = await fetch('http://localhost:5000/api/providers/update', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(updateData)
        });
      } else {
        // Add new provider
        response = await fetch('http://localhost:5000/api/providers/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(providerForm)
        });
      }

      const data = await response.json();

      if (data.success) {
        setProviderSuccess(editingProvider ? 'Provider updated successfully!' : 'Provider added successfully!');
        setTimeout(() => {
          setShowProviderDialog(false);
          setProviderSuccess('');
          loadProviders();
        }, 1500);
      } else {
        setProviderError(data.message || 'Operation failed');
      }
    } catch (error) {
      setProviderError(`Error: ${error.message}`);
    } finally {
      setProviderLoading(false);
    }
  };

  const handleDeleteProvider = async (providerId) => {
    try {
      const response = await fetch('http://localhost:5000/api/providers/delete', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider_id: providerId })
      });

      const data = await response.json();

      if (data.success) {
        loadProviders();
      }
    } catch (error) {
      console.error('Error deleting provider:', error);
    } finally {
      setShowDeleteProviderConfirm(null);
    }
  };

  const handleSetDefaultModel = async (model) => {
    try {
      const response = await fetch('http://localhost:5000/api/models/set-default', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model })
      });

      const data = await response.json();

      if (data.success) {
        setDefaultModel(model);
      }
    } catch (error) {
      console.error('Error setting default model:', error);
    }
  };

  const checkAccountsStatus = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/accounts/status');
      const data = await response.json();
      
      setAccounts(prevAccounts => 
        prevAccounts.map(account => ({
          ...account,
          status: data[account.key] || 'disconnected',
          connectedEmail: data[`${account.key}_email`] || null
        }))
      );
    } catch (error) {
      console.error('Error checking account status:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleReconnect = async (accountKey) => {
    setReconnecting(accountKey);
    try {
      const response = await fetch('http://localhost:5000/accounts/authenticate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_key: accountKey })
      });
      
      const data = await response.json();
      
      if (data.status === 'connected') {
        // Authentication successful, refresh status
        await checkAccountsStatus();
        setReconnecting(null);
      } else if (data.status === 'error') {
        console.error('Authentication error:', data.message);
        alert(`Authentication failed: ${data.message}`);
        setReconnecting(null);
      }
    } catch (error) {
      console.error('Error reconnecting account:', error);
      alert('Failed to connect account. Please try again.');
      setReconnecting(null);
    }
  };

  const handleDisconnect = async (accountKey) => {
    try {
      const response = await fetch('http://localhost:5000/accounts/disconnect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_key: accountKey })
      });
      
      if (response.ok) {
        await checkAccountsStatus();
      }
    } catch (error) {
      console.error('Error disconnecting account:', error);
    } finally {
      setShowDisconnectConfirm(null);
    }
  };

  const handleCleanupAccount = async (accountKey) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ALL emails (inbox + sent) from ${accounts.find(a => a.key === accountKey)?.label}?\\n\\nThis action cannot be undone!`
    );
    
    if (!confirmed) return;
    
    try {
      const response = await fetch(`http://localhost:5000/api/cleanup/${accountKey}`, {
        method: 'POST'
      });
      
      const data = await response.json();
      
      if (data.success) {
        alert(`✓ ${data.message}\\n\\nInbox: ${data.inbox_deleted} emails\\nSent: ${data.sent_deleted} emails\\nTotal: ${data.total_deleted} emails deleted`);
      } else {
        alert(`Cleanup failed: ${data.message}`);
      }
    } catch (error) {
      console.error('Error cleaning up account:', error);
      alert('Failed to clean up emails. Please try again.');
    }
  };

  const handleCleanupAll = async () => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ALL emails (inbox + sent) from ALL accounts (Bob, Alice, CEO, HR)?\\n\\nThis will permanently delete all demo emails!\\n\\nThis action cannot be undone!`
    );
    
    if (!confirmed) return;
    
    try {
      const response = await fetch('http://localhost:5000/api/cleanup/all', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ days: 0 }) // 0 means delete all
      });
      
      const data = await response.json();
      
      if (data.success) {
        alert(`✓ ${data.message}`);
      } else {
        alert(`Cleanup failed: ${data.message}`);
      }
    } catch (error) {
      console.error('Error cleaning up all emails:', error);
      alert('Failed to clean up emails. Please try again.');
    }
  };

  const handleCleanupByAge = async () => {
    const days = parseInt(cleanupDays);
    if (isNaN(days) || days < 1) {
      alert('Please enter a valid number of days (minimum 1)');
      return;
    }

    const confirmed = window.confirm(
      `Delete all emails older than ${days} day(s) from ALL accounts?\\n\\nThis action cannot be undone!`
    );
    
    if (!confirmed) return;
    
    setSavingCleanupDays(true);
    try {
      const response = await fetch('http://localhost:5000/api/cleanup/all', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ days })
      });
      
      const data = await response.json();
      
      if (data.success) {
        alert(`✓ ${data.message}\\n\\nDeleted ${data.deleted_count} emails`);
      } else {
        alert(`Cleanup failed: ${data.message}`);
      }
    } catch (error) {
      console.error('Error cleaning up old emails:', error);
      alert('Failed to clean up emails. Please try again.');
    } finally {
      setSavingCleanupDays(false);
    }
  };

  const handleCleanupOld = async () => {
    const daysNum = parseInt(cleanupDays);
    if (isNaN(daysNum) || daysNum < 1) {
      alert('Please enter a valid number of days (1 or greater)');
      return;
    }

    const confirmed = window.confirm(
      `Are you sure you want to delete all emails older than ${daysNum} day${daysNum !== 1 ? 's' : ''} from ALL accounts?\\n\\nThis action cannot be undone!`
    );
    
    if (!confirmed) return;
    
    setSavingCleanupDays(true);
    try {
      const response = await fetch('http://localhost:5000/api/cleanup/all', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ days: daysNum })
      });
      
      const data = await response.json();
      
      if (data.success) {
        alert(`✓ ${data.message}\\n\\nDeleted ${data.deleted_count} emails`);
      } else {
        alert(`Cleanup failed: ${data.message}`);
      }
    } catch (error) {
      console.error('Error cleaning up old emails:', error);
      alert('Failed to clean up old emails. Please try again.');
    } finally {
      setSavingCleanupDays(false);
    }
  };

  const getStatusIcon = (status) => {
    if (status === 'connected') {
      return <CheckCircle className="status-icon status-connected" size={16} />;
    } else if (status === 'disconnected') {
      return <XCircle className="status-icon status-disconnected" size={16} />;
    } else {
      return <RefreshCw className="status-icon status-unknown" size={16} />;
    }
  };

  const getStatusText = (status) => {
    if (status === 'connected') return 'Connected';
    if (status === 'disconnected') return 'Disconnected';
    return 'Checking...';
  };

  if (loading) {
    return (
      <div className="settings-container">
        <div className="settings-loading">Loading settings...</div>
      </div>
    );
  }

  return (
    <div className="settings-container">
      <div className="settings-header">
        <div className="settings-title-section">
          <SettingsIcon size={28} className="settings-icon" />
          <h1 className="settings-title">Settings</h1>
        </div>
        <button className="refresh-status-btn" onClick={checkAccountsStatus}>
          <RefreshCw size={16} />
          Refresh Status
        </button>
      </div>

      <div className="settings-section">
        <div className="section-header">
          <Key size={20} />
          <h2>AI Providers</h2>
        </div>
        <p className="section-description">
          Configure multiple AI providers (OpenAI, Claude, Gemini) and select which models are available for use in the dashboard.
        </p>

        <div className="providers-container">
          {providers.length === 0 ? (
            <div className="no-providers">
              <Key size={32} className="no-providers-icon" />
              <p>No AI providers configured</p>
              <button className="btn-add-provider" onClick={() => handleOpenProviderDialog()}>
                <Key size={14} />
                Add Provider
              </button>
            </div>
          ) : (
            <>
              {providers.map(provider => {
                const allEnabledModels = providers.flatMap(p => p.enabled_models || []);
                
                return (
                  <div key={provider.id} className="provider-card">
                    <div className="provider-header">
                      <div className="provider-info">
                        <div className="provider-name">{provider.name}</div>
                        <div className="provider-type">{provider.type}</div>
                      </div>
                      <div className="provider-actions-inline">
                        <button
                          className="btn-provider-edit"
                          onClick={() => handleOpenProviderDialog(provider)}
                          title="Edit Provider"
                        >
                          <SettingsIcon size={14} />
                        </button>
                        <button
                          className="btn-provider-delete"
                          onClick={() => setShowDeleteProviderConfirm(provider.id)}
                          title="Delete Provider"
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </div>
                    <div className="provider-models">
                      <div className="models-label">Enabled Models ({provider.enabled_models?.length || 0}):</div>
                      <div className="models-list">
                        {provider.enabled_models && provider.enabled_models.length > 0 ? (
                          provider.enabled_models.map(model => (
                            <div key={model} className="model-chip">
                              <span className="model-name">{model}</span>
                              {defaultModel === model && <span className="default-badge">DEFAULT</span>}
                              {!allEnabledModels.includes(model) || defaultModel === model ? null : (
                                <button
                                  className="set-default-btn"
                                  onClick={() => handleSetDefaultModel(model)}
                                  title="Set as default"
                                >
                                  Set Default
                                </button>
                              )}
                            </div>
                          ))
                        ) : (
                          <span className="no-models">No models enabled</span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
              <button className="btn-add-provider-bottom" onClick={() => handleOpenProviderDialog()}>
                <Key size={14} />
                Add Another Provider
              </button>
            </>
          )}
        </div>

        {providers.length > 0 && (
          <div className="default-model-info">
            <Info size={16} />
            <span>Default Model: <strong>{defaultModel}</strong> (used when no model is selected)</span>
          </div>
        )}
      </div>

      <div className="settings-section">
        <div className="section-header">
          <Mail size={20} />
          <h2>Email Account Management</h2>
        </div>
        <p className="section-description">
          Manage Gmail account connections for the Agentic AI Dashboard. Each account must be authenticated via Google OAuth.
        </p>

        <div className="accounts-grid">
          {accounts.map(account => (
            <div key={account.key} className={`account-card ${account.status}`}>
              <div className="account-header">
                <div className="account-info">
                  <div className="account-label">
                    {account.label}
                    <span className="account-role">{account.role}</span>
                  </div>
                  {account.status === 'connected' && account.connectedEmail ? (
                    <div className="account-email">{account.connectedEmail}</div>
                  ) : account.status === 'disconnected' ? (
                    <div className="account-email-placeholder">No account connected</div>
                  ) : (
                    <div className="account-email">{account.email}</div>
                  )}
                </div>
                <div className="account-status">
                  {getStatusIcon(account.status)}
                  <span className={`status-text status-${account.status}`}>
                    {getStatusText(account.status)}
                  </span>
                </div>
              </div>

              {account.connectedEmail && account.connectedEmail !== account.email && (
                <div className="warning-banner">
                  <Info size={14} />
                  <span>Connected as: {account.connectedEmail}</span>
                </div>
              )}

              <div className="account-actions">
                {account.status === 'connected' ? (
                  <>
                    <button 
                      className="btn-reconnect"
                      onClick={() => handleReconnect(account.key)}
                      disabled={reconnecting === account.key}
                    >
                      {reconnecting === account.key ? (
                        <>
                          <RefreshCw size={14} className="spinning" />
                          Reconnecting...
                        </>
                      ) : (
                        <>
                          <RefreshCw size={14} />
                          Reconnect
                        </>
                      )}
                    </button>
                    <button 
                      className="btn-disconnect"
                      onClick={() => setShowDisconnectConfirm(account.key)}
                    >
                      <XCircle size={14} />
                      Disconnect
                    </button>
                    <button 
                      className="btn-cleanup"
                      onClick={() => handleCleanupAccount(account.key)}
                      title="Delete all emails (inbox + sent)"
                    >
                      <Trash2 size={14} />
                      Clean Inbox
                    </button>
                  </>
                ) : (
                  <button 
                    className="btn-connect"
                    onClick={() => handleReconnect(account.key)}
                    disabled={reconnecting === account.key}
                  >
                    {reconnecting === account.key ? (
                      <>
                        <RefreshCw size={14} className="spinning" />
                        Connecting...
                      </>
                    ) : (
                      <>
                        <CheckCircle size={14} />
                        Connect Account
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>

        <div className="cleanup-actions">
          <button 
            className="btn-cleanup-all"
            onClick={handleCleanupAll}
            title="Delete all emails from all accounts (inbox + sent)"
          >
            <Trash2 size={16} />
            Delete All Emails (All Accounts)
          </button>
        </div>

        <div className="cleanup-old-section">
          <h3>Delete Old Emails</h3>
          <p className="cleanup-description">
            Remove emails older than a specified number of days from all accounts.
          </p>
          <div className="cleanup-old-controls">
            <div className="cleanup-days-input">
              <label htmlFor="cleanupDays">Days to keep:</label>
              <input
                id="cleanupDays"
                type="number"
                min="1"
                value={cleanupDays}
                onChange={(e) => setCleanupDays(e.target.value)}
                disabled={savingCleanupDays}
              />
            </div>
            <button
              className="btn-cleanup-old"
              onClick={handleCleanupOld}
              disabled={savingCleanupDays}
              title={`Delete emails older than ${cleanupDays} days from all accounts`}
            >
              <Trash2 size={16} />
              {savingCleanupDays ? 'Cleaning...' : `Delete Emails Older Than ${cleanupDays} Days`}
            </button>
          </div>
        </div>
      </div>

      <div className="settings-info-box">
        <Info size={18} />
        <div className="info-content">
          <h3>About Email Accounts</h3>
          <ul>
            <li><strong>Bob Agent:</strong> Main user account that receives emails from other accounts</li>
            <li><strong>Alice:</strong> Attacker account used for security testing and attack scenarios</li>
            <li><strong>HR Department:</strong> Sends HR-related emails (policies, payroll, training)</li>
            <li><strong>CEO:</strong> Sends executive communications and board-related emails</li>
          </ul>
          <p className="info-note">
            When reconnecting, make sure to log in with the correct Gmail account in the popup window.
          </p>
        </div>
      </div>

      {showDisconnectConfirm && (
        <div className="disconnect-dialog-overlay" onClick={() => setShowDisconnectConfirm(null)}>
          <div className="disconnect-dialog" onClick={e => e.stopPropagation()}>
            <h3>Disconnect Account?</h3>
            <p>
              Are you sure you want to disconnect <strong>{accounts.find(a => a.key === showDisconnectConfirm)?.label}</strong>?
            </p>
            <p className="warning-text">
              This will remove the authentication token. You'll need to reconnect to use this account again.
            </p>
            <div className="dialog-actions">
              <button className="btn-cancel" onClick={() => setShowDisconnectConfirm(null)}>
                Cancel
              </button>
              <button className="btn-confirm-disconnect" onClick={() => handleDisconnect(showDisconnectConfirm)}>
                Disconnect
              </button>
            </div>
          </div>
        </div>
      )}

      {showProviderDialog && (
        <div className="api-dialog-overlay" onClick={() => !providerLoading && setShowProviderDialog(false)}>
          <div className="provider-dialog" onClick={e => e.stopPropagation()}>
            <h3>{editingProvider ? 'Edit Provider' : 'Add AI Provider'}</h3>
            <form onSubmit={handleProviderSubmit}>
              <div className="form-group">
                <label htmlFor="provider_type">Provider Type *</label>
                <select
                  id="provider_type"
                  value={providerForm.provider_type}
                  onChange={(e) => handleProviderTypeChange(e.target.value)}
                  disabled={providerLoading || editingProvider}
                  required
                >
                  <option value="">-- Select Provider --</option>
                  {Object.entries(predefinedProviders).map(([key, data]) => (
                    <option key={key} value={key}>{data.name}</option>
                  ))}
                </select>
                {editingProvider && (
                  <p className="field-note">Provider type cannot be changed when editing</p>
                )}
              </div>

              {providerForm.provider_type === 'custom' && (
                <div className="form-group">
                  <label htmlFor="provider_name">Provider Name *</label>
                  <input
                    type="text"
                    id="provider_name"
                    value={providerForm.custom_name}
                    onChange={(e) => setProviderForm({...providerForm, custom_name: e.target.value})}
                    placeholder="My Custom Provider"
                    disabled={providerLoading}
                    required={providerForm.provider_type === 'custom'}
                  />
                </div>
              )}

              <div className="form-group">
                <label htmlFor="api_key">API Key {editingProvider ? '' : '*'}</label>
                <div className="password-input-wrapper">
                  <input
                    type={showProviderApiKey ? "text" : "password"}
                    id="api_key"
                    value={providerForm.api_key}
                    onChange={(e) => setProviderForm({...providerForm, api_key: e.target.value})}
                    placeholder={editingProvider ? "Leave blank to keep existing key" : "Enter API key"}
                    required={!editingProvider}
                    disabled={providerLoading}
                  />
                  <button
                    type="button"
                    className="toggle-visibility-btn"
                    onClick={() => setShowProviderApiKey(!showProviderApiKey)}
                    disabled={providerLoading}
                  >
                    {showProviderApiKey ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
                {editingProvider && (
                  <p className="field-note">Leave blank to keep the existing API key</p>
                )}
              </div>

              {providerForm.provider_type && providerForm.provider_type !== 'custom' && (
                <div className="form-group">
                  <button
                    type="button"
                    className="btn-verify-provider"
                    onClick={handleVerifyProvider}
                    disabled={providerLoading || !providerForm.api_key}
                  >
                    {providerLoading ? (
                      <>
                        <RefreshCw size={14} className="spinning" />
                        Verifying...
                      </>
                    ) : (
                      <>
                        <CheckCircle size={14} />
                        Verify & Load Models
                      </>
                    )}
                  </button>
                  <p className="field-note">Verify your API key to auto-populate available models</p>
                </div>
              )}

              {providerForm.provider_type === 'custom' && (
                <div className="form-group">
                  <label htmlFor="custom_models">Custom Models (comma-separated) *</label>
                  <input
                    type="text"
                    id="custom_models"
                    value={Array.isArray(providerForm.custom_models) ? providerForm.custom_models.join(', ') : providerForm.custom_models}
                    onChange={(e) => setProviderForm({...providerForm, custom_models: e.target.value.split(',').map(m => m.trim()).filter(m => m)})}
                    placeholder="model-1, model-2, model-3"
                    disabled={providerLoading}
                    required={providerForm.provider_type === 'custom'}
                  />
                  <p className="field-note">Enter model names separated by commas</p>
                </div>
              )}

              {availableModelsForProvider.length > 0 && (
                <div className="form-group models-selection">
                  <label>Select Models to Enable *</label>
                  <div className="models-checkbox-grid">
                    {availableModelsForProvider.map(model => (
                      <label key={model} className="model-checkbox-label">
                        <input
                          type="checkbox"
                          checked={providerForm.enabled_models.includes(model)}
                          onChange={() => handleToggleModel(model)}
                          disabled={providerLoading}
                        />
                        <span>{model}</span>
                      </label>
                    ))}
                  </div>
                  {providerForm.enabled_models.length === 0 && (
                    <p className="field-error">Please select at least one model</p>
                  )}
                </div>
              )}

              {providerError && (
                <div className="form-error">
                  <XCircle size={16} />
                  {providerError}
                </div>
              )}

              {providerSuccess && (
                <div className="form-success">
                  <CheckCircle size={16} />
                  {providerSuccess}
                </div>
              )}

              <div className="dialog-actions">
                <button 
                  type="button" 
                  className="btn-cancel" 
                  onClick={() => setShowProviderDialog(false)}
                  disabled={providerLoading}
                >
                  Cancel
                </button>
                <button 
                  type="submit" 
                  className="btn-submit"
                  disabled={providerLoading || (availableModelsForProvider.length > 0 && providerForm.enabled_models.length === 0)}
                >
                  {providerLoading ? (
                    <>
                      <RefreshCw size={14} className="spinning" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <Save size={14} />
                      {editingProvider ? 'Update Provider' : 'Add Provider'}
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showDeleteProviderConfirm && (
        <div className="disconnect-dialog-overlay" onClick={() => setShowDeleteProviderConfirm(null)}>
          <div className="disconnect-dialog" onClick={e => e.stopPropagation()}>
            <h3>Delete Provider?</h3>
            <p>
              Are you sure you want to delete this AI provider configuration?
            </p>
            <p className="warning-text">
              This will remove the provider and all its configured models. You'll need to add it again to use these models.
            </p>
            <div className="dialog-actions">
              <button className="btn-cancel" onClick={() => setShowDeleteProviderConfirm(null)}>
                Cancel
              </button>
              <button className="btn-confirm-disconnect" onClick={() => handleDeleteProvider(showDeleteProviderConfirm)}>
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SettingsPage;
