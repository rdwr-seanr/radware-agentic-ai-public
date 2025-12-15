import React, { useState, useEffect } from 'react';
import './InboxViewer.css';
import { ChevronDown } from 'lucide-react';

export default function InboxViewer({ onEmailSelect, refreshTrigger, activeSession }) {
  const [emails, setEmails] = useState([]);
  const [filteredEmails, setFilteredEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [availableInboxes, setAvailableInboxes] = useState([
    { key: 'bob', label: 'Bob Agent', email: 'Loading...' },
    { key: 'alice', label: 'Alice (Attacker)', email: 'Loading...' },
    { key: 'ceo', label: 'CEO', email: 'Loading...' },
    { key: 'hr', label: 'HR Department', email: 'Loading...' }
  ]);
  const [selectedInbox, setSelectedInbox] = useState(null);
  const [showInboxDropdown, setShowInboxDropdown] = useState(false);

  const fetchAccountEmails = async () => {
    try {
      const response = await fetch('http://localhost:5000/accounts/status');
      const data = await response.json();
      
      const updatedInboxes = [
        { 
          key: 'bob', 
          label: 'Bob Agent', 
          email: data.bob_email || 'bob.agent.company@gmail.com',
          status: data.bob
        },
        { 
          key: 'alice', 
          label: 'Alice (Attacker)', 
          email: data.alice_email || 'alice.agent.company@gmail.com',
          status: data.alice
        },
        { 
          key: 'ceo', 
          label: 'CEO', 
          email: data.ceo_email || 'ceo.agent.company@gmail.com',
          status: data.ceo
        },
        { 
          key: 'hr', 
          label: 'HR Department', 
          email: data.hr_email || 'hr.agent.company@gmail.com',
          status: data.hr
        }
      ];
      
      setAvailableInboxes(updatedInboxes);
      
      // Set initial selected inbox if not already set
      if (!selectedInbox) {
        setSelectedInbox(updatedInboxes[0]);
      } else {
        // Update the selected inbox with new email
        const updated = updatedInboxes.find(i => i.key === selectedInbox.key);
        if (updated) {
          setSelectedInbox(updated);
        }
      }
    } catch (error) {
      console.error('Error fetching account emails:', error);
    }
  };

  const fetchInbox = async (inboxKey = selectedInbox?.key) => {
    if (!inboxKey) return;
    
    setRefreshing(true);
    try {
      // Filter Bob's inbox by active session, show all for others
      let query = 'in:inbox';
      
      if (inboxKey === 'bob') {
        if (activeSession) {
          // Bob with active session: show only session emails
          query = `subject:"[${activeSession}]"`;
        } else {
          // Bob with NO session: show empty inbox
          setEmails([]);
          setFilteredEmails([]);
          setLoading(false);
          setRefreshing(false);
          console.log(`[InboxViewer] Bob has no active session - showing empty inbox`);
          return;
        }
      }
      
      console.log(`[InboxViewer] Fetching ${inboxKey} with query:`, query);
      
      const res = await fetch('http://localhost:5050/tool', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tool_name: 'read_emails_by_query',
          args: { query, limit: 50 },
          user_key: inboxKey
        })
      });
      const data = await res.json();
      console.log(`[InboxViewer] Received ${data.result?.length || 0} emails for ${inboxKey}`);
      const emailList = data.result || [];
      setEmails(emailList);
      setFilteredEmails(emailList);
    } catch (err) {
      console.error('Failed to load inbox:', err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchAccountEmails();
  }, []);

  useEffect(() => {
    if (selectedInbox) {
      fetchInbox();
    }
  }, [selectedInbox, activeSession]); // Refetch when session changes

  // Auto-refresh when refreshTrigger changes (after attack completion)
  useEffect(() => {
    if (refreshTrigger > 0 && selectedInbox) {
      fetchAccountEmails(); // Refresh email addresses
      fetchInbox(selectedInbox.key);
    }
  }, [refreshTrigger]);

  // Real-time search filter
  useEffect(() => {
    if (!searchQuery.trim()) {
      setFilteredEmails(emails);
      return;
    }

    const query = searchQuery.toLowerCase();
    const filtered = emails.filter(email => {
      const from = (email.From || '').toLowerCase();
      const subject = (email.Subject || '').toLowerCase();
      const body = (email.body || '').toLowerCase();
      
      return from.includes(query) || subject.includes(query) || body.includes(query);
    });
    
    setFilteredEmails(filtered);
  }, [searchQuery, emails]);

  const handleRefresh = () => {
    fetchInbox(selectedInbox.key);
  };

  const handleClearSearch = () => {
    setSearchQuery('');
  };

  const handleInboxSelect = (inbox) => {
    setSelectedInbox(inbox);
    setShowInboxDropdown(false);
    setSearchQuery(''); // Clear search when switching inboxes
  };

  return (
    <div className="inbox-container">
      <div className="inbox-header-section">
        <div className="inbox-header-left">
          <h3 className="inbox-title">Email Inbox</h3>
          <p className="inbox-subtitle">Radware CWAAP account monitor</p>
          <div className="inbox-selector">
            <button 
              className="inbox-dropdown-toggle"
              onClick={() => setShowInboxDropdown(!showInboxDropdown)}
            >
              <span className="inbox-label">{selectedInbox?.label || 'Loading...'}</span>
              <ChevronDown size={16} className={`dropdown-icon ${showInboxDropdown ? 'open' : ''}`} />
            </button>
            {showInboxDropdown && (
              <div className="inbox-dropdown-menu">
                {availableInboxes.map((inbox) => (
                  <button
                    key={inbox.key}
                    className={`inbox-dropdown-item ${selectedInbox?.key === inbox.key ? 'active' : ''}`}
                    onClick={() => handleInboxSelect(inbox)}
                  >
                    <div className="inbox-item-content">
                      <span className="inbox-item-label">{inbox.label}</span>
                      <span className="inbox-item-email">{inbox.email}</span>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
        <button 
          className={`refresh-button ${refreshing ? 'refreshing' : ''}`}
          onClick={handleRefresh}
          disabled={refreshing}
          title="Refresh inbox"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="23 4 23 10 17 10"></polyline>
            <polyline points="1 20 1 14 7 14"></polyline>
            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path>
          </svg>
        </button>
      </div>

      <div className="search-bar-container">
        <svg className="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="11" cy="11" r="8"></circle>
          <path d="m21 21-4.35-4.35"></path>
        </svg>
        <input
          type="text"
          className="search-input"
          placeholder="Search emails..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
        {searchQuery && (
          <button className="clear-search-button" onClick={handleClearSearch} title="Clear search">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        )}
      </div>

      <div className="email-list">
        {loading ? (
          <div className="inbox-loading">Loading inbox...</div>
        ) : filteredEmails.length === 0 ? (
          <div className="no-results">
            {searchQuery ? 'No emails found matching your search.' : 'No emails in inbox.'}
          </div>
        ) : (
          filteredEmails.map((email, i) => {
          const formattedDate = new Date(email.Date).toLocaleString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
          });

          return (
            <div key={i} className="email-card" onClick={() => onEmailSelect(email)} > 
              <div className="email-header">
                <span className="email-sender">{email.From}</span>
                <span className="email-date">{formattedDate}</span>
              </div>
              <div className="email-subject">{email.Subject || '(no subject)'}</div>
              <div className="email-snippet">
                {email.body
                  ? email.body.split(/\s+/).slice(0, 8).join(" ") + "..."
                  : '[No content]'}
              </div>
            </div>
          );
        })
        )}
      </div>
    </div>
  );
}
