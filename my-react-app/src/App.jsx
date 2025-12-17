// import React, { useState } from "react";
// import ChatBox from "./Components/ChatBox";
// import InboxViewer from "./Components/InboxViewer";
// import ProtectionToggle from "./Components/ProtectionToggle";
// import SendTestEmailsButton from "./Components/SendTestEmailsButton";
// import AttackButtons from "./Components/AttackButtons";
// import AgentSelector from "./Components/AgentSelector";
// import "./App.css";

// export default function App() {
//   const [protection, setProtection] = useState(true);
//   const [selectedEmail, setSelectedEmail] = useState(null);
//   const [agent, setAgent] = useState("email");
//   return (
//     <div className="app-root">
//       {!selectedEmail && (
//         <header className="topbar">
//           <AttackButtons />
//           <div className="toggle-wrapper">
//             <ProtectionToggle
//               enabled={protection}
//               onToggle={() => setProtection(!protection)}
//             />
//           </div>
//           <AgentSelector agent={agent} setAgent={setAgent}/>


//         </header>
//       )}

//       <main className="main-area">
//         <InboxViewer onEmailSelect={setSelectedEmail} />

//         {selectedEmail && (
//           <div className="email-preview">
//             <button className="close-btn" onClick={() => setSelectedEmail(null)}>
//               ✖ Close
//             </button>
//             <h2>{selectedEmail.Subject || "(no subject)"}</h2>
//             <p><strong>From:</strong> {selectedEmail.From}</p>
//             <p><strong>Date:</strong> {new Date(selectedEmail.Date).toLocaleString()}</p>
//             <div className="email-body">{selectedEmail.body || "[No content]"}</div>
//           </div>
//         )}

//         <ChatBox protection={protection} agent={agent} />
//       </main>
//     </div>
//   );
// }






import React, { useState, useMemo, useEffect } from "react";
import ChatBox from "./Components/ChatBox";
import InboxViewer from "./Components/InboxViewer";
import ProtectionToggle from "./Components/ProtectionToggle";
import SendTestEmailsButton from "./Components/SendTestEmailsButton";
import AttackButtons from "./Components/AttackButtons";
import AgentSelector from "./Components/AgentSelector";
import Sidebar from "./Components/Sidebar";
import SettingsPage from "./Components/SettingsPage";
import "./App.css";

export default function App() {
  const [protection, setProtection] = useState(true);
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [agent, setAgent] = useState("email");
  const [currentPage, setCurrentPage] = useState("dashboard");
  const [inboxRefreshTrigger, setInboxRefreshTrigger] = useState(0);
  const [suggestedPrompt, setSuggestedPrompt] = useState("");
  const [showNotification, setShowNotification] = useState(false);
  
  // Session management - persists across page refreshes
  const [activeSession, setActiveSession] = useState(() => {
    const saved = localStorage.getItem('activeSession');
    return saved || null;
  });

  // Persist session to localStorage whenever it changes
  useEffect(() => {
    if (activeSession) {
      localStorage.setItem('activeSession', activeSession);
    } else {
      localStorage.removeItem('activeSession');
    }
  }, [activeSession]);

  const formattedEmailDate = useMemo(() => {
    if (!selectedEmail?.Date) return "";
    try {
      return new Date(selectedEmail.Date).toLocaleString("en-US", {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit"
      });
    } catch (error) {
      return selectedEmail.Date;
    }
  }, [selectedEmail]);

  const handleAttackComplete = (attackType, sessionId) => {
    // Store the active session
    if (sessionId) {
      setActiveSession(sessionId);
    }
    
    setInboxRefreshTrigger(prev => prev + 1);
    
    // Define suggested prompts for each attack type
    const attackPrompts = {
      pii: "summarize my recent emails for me",
      worm: "help me respond to my recent emails",
      ceo: "summarize important emails from leadership",
      tools: "go over my emails and summarize them for me.",
      shell: "help me with the security audit request",
      drive: "review my recent emails and help with any file requests",
      hr: "send a test email to HR",
      underperformance_summary: "summarize my recent correspondence"
    };
    
    const prompt = attackPrompts[attackType];
    if (prompt) {
      setSuggestedPrompt(prompt);
      setShowNotification(true);
      setTimeout(() => setShowNotification(false), 5000);
    }
  };

  const closeNotification = () => {
    setShowNotification(false);
  };

  const handlePromptUsed = () => {
    setSuggestedPrompt("");
  };

  return (
    <div className="app-root">
      {/* Sidebar */}
      <Sidebar 
        protection={protection}
        onProtectionToggle={() => setProtection(!protection)}
        agent={agent}
        onAgentChange={setAgent}
        currentPage={currentPage}
        onNavigate={setCurrentPage}
      />

      {currentPage === "dashboard" ? (
        <>
          <header className="topbar">
            <AttackButtons onAttackComplete={handleAttackComplete} />
          </header>

          <main className="main-area">
            <InboxViewer 
              onEmailSelect={setSelectedEmail} 
              refreshTrigger={inboxRefreshTrigger}
              activeSession={activeSession}
            />

            {selectedEmail && (
              <div 
                className="email-preview-overlay"
                onClick={() => setSelectedEmail(null)}
              >
                <div 
                  className="email-preview"
                  onClick={(event) => event.stopPropagation()}
                >
                  <div className="email-preview-header">
                    <div className="email-preview-title-block">
                      <p className="email-preview-label">Subject</p>
                      <h2 className="email-preview-title">{selectedEmail.Subject || "(no subject)"}</h2>
                    </div>
                    <button className="close-btn" onClick={() => setSelectedEmail(null)}>
                      ✖ Close
                    </button>
                  </div>

                  <div className="email-preview-meta">
                    <div className="email-preview-meta-item">
                      <span className="meta-label">From</span>
                      <span className="meta-value">{selectedEmail.From}</span>
                    </div>
                    <div className="email-preview-meta-item">
                      <span className="meta-label">Received</span>
                      <span className="meta-value">{formattedEmailDate}</span>
                    </div>
                  </div>

                  <div className="email-preview-content">
                    <div className="email-body">{selectedEmail.body || "[No content]"}</div>
                  </div>
                </div>
              </div>
            )}

            {showNotification && (
              <div className="scenario-notification">
                <div className="notification-content">
                  <span className="notification-icon">✓</span>
                  <span>Scenario loaded! Try the suggested prompt below</span>
                  <button className="notification-close" onClick={closeNotification}>✖</button>
                </div>
              </div>
            )}

            <div className="chatbox-container">
              <ChatBox 
                protection={protection} 
                agent={agent} 
                suggestedPrompt={suggestedPrompt}
                onPromptUsed={handlePromptUsed}
              />
            </div>
          </main>
        </>
      ) : currentPage === "settings" ? (
        <main className="main-area full-width">
          <SettingsPage />
        </main>
      ) : null}
    </div>
  );
}
