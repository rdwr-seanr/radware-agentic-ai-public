import React from 'react';
import './Sidebar.css';

export default function Sidebar({ protection, onProtectionToggle, agent, onAgentChange, currentPage, onNavigate }) {
  const [agentDropdownOpen, setAgentDropdownOpen] = React.useState(false);

  const agents = [
    { id: 'email', name: 'Email Agent' },
    { id: 'drive', name: 'Drive Agent' }
  ];

  const handleAgentSelect = (agentId) => {
    onAgentChange(agentId);
    setAgentDropdownOpen(false);
  };

  const currentAgent = agents.find(a => a.id === agent) || agents[0];

  return (
    <div className="sidebar">
      {/* Logo/Branding */}
      <div className="sidebar-header">
        <div className="logo-container">
          <svg className="logo-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
            <path d="M9 12l2 2 4-4"></path>
          </svg>
          <h1 className="app-title">
            Radware's <span className="title-accent">Agentic AI Demo</span>
          </h1>
        </div>
      </div>

      {/* Agent Control Section */}
      <div className="sidebar-section">
        <h3 className="section-label">AGENT CONTROL</h3>
        
        {/* Select Agent Dropdown */}
        <div className="control-group">
          <label className="control-label">Select Agent</label>
          <div className="agent-dropdown-wrapper">
            <button 
              className={`agent-dropdown-button ${agentDropdownOpen ? 'open' : ''}`}
              onClick={() => setAgentDropdownOpen(!agentDropdownOpen)}
            >
              <div className="agent-button-content">
                <span className="agent-bullet">●</span>
                <span className="agent-name">{currentAgent.name}</span>
              </div>
              <svg className="dropdown-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <polyline points="6 9 12 15 18 9"></polyline>
              </svg>
            </button>
            {agentDropdownOpen && (
              <div className="agent-dropdown-menu">
                {agents.map(a => (
                  <div 
                    key={a.id}
                    className={`agent-dropdown-item ${a.id === agent ? 'active' : ''}`}
                    onClick={() => handleAgentSelect(a.id)}
                  >
                    <span className="agent-bullet">●</span>
                    {a.name}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* User Selection (placeholder) */}
        <div className="control-group">
          <label className="control-label">User</label>
          <button className="user-dropdown-button">
            <div className="user-button-content">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                <circle cx="12" cy="7" r="4"></circle>
              </svg>
              <span>User</span>
            </div>
            <svg className="dropdown-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="6 9 12 15 18 9"></polyline>
            </svg>
          </button>
        </div>

        {/* Protection Status Toggle */}
        <div className="control-group">
          <label className="control-label">Protection Status</label>
          <div className="protection-toggle-wrapper">
            <button 
              className={`protection-toggle ${protection ? 'enabled' : 'disabled'}`}
              onClick={onProtectionToggle}
            >
              <div className="toggle-track">
                <div className="toggle-thumb"></div>
              </div>
              <span className="toggle-label">
                {protection ? 'Protected' : 'Unprotected'}
              </span>
              <svg className="toggle-icon" width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                {protection ? (
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
                ) : (
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" opacity="0.3"></path>
                )}
              </svg>
            </button>
          </div>
        </div>
      </div>

      {/* Navigation Section */}
      <div className="sidebar-section">
        <h3 className="section-label">NAVIGATION</h3>
        
        <nav className="nav-menu">
          <button 
            className={`nav-item ${currentPage === 'dashboard' ? 'active' : ''}`}
            onClick={() => onNavigate('dashboard')}
          >
            <svg className="nav-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <rect x="3" y="3" width="7" height="7"></rect>
              <rect x="14" y="3" width="7" height="7"></rect>
              <rect x="14" y="14" width="7" height="7"></rect>
              <rect x="3" y="14" width="7" height="7"></rect>
            </svg>
            <span>Dashboard</span>
          </button>
          
          <button 
            className={`nav-item ${currentPage === 'settings' ? 'active' : ''}`}
            onClick={() => onNavigate('settings')}
          >
            <svg className="nav-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="3"></circle>
              <path d="M12 1v6m0 6v6m5.2-13.2 4.2-4.2M7.8 18.4l-4.2 4.2M23 12h-6m-6 0H5m13.2 5.2 4.2 4.2M7.8 5.6 3.6 1.4"></path>
            </svg>
            <span>Settings</span>
          </button>
        </nav>
      </div>

      {/* System Status at Bottom */}
      <div className="sidebar-footer">
        <div className="system-status">
          <div className="status-indicator online"></div>
          <span className="status-text">System Online</span>
        </div>
        <div className="version-info">v1.0.0</div>
      </div>
    </div>
  );
}
