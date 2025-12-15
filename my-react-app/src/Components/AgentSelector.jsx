import React, { useState } from "react";
import "./AgentSelector.css";

export default function AgentSelector({ agent, setAgent }) {
      const [showAgents, setShowAgents] = useState(false);

    return <div className="agent-selector" style={{ top: '20px', right: '450px' }}>
            <button onClick={() => setShowAgents(!showAgents)}>
              {agent === "email" ? "Email Agent ▾" : "Drive Agent ▾"}
            </button>
            {showAgents && (
              <ul className="agent-list">
                <li onClick={() => { setAgent("email"); setShowAgents(false); }}>
                  Email Agent
                </li>
                <li onClick={() => { setAgent("drive"); setShowAgents(false); }}>
                  Drive Agent
                </li>
              </ul>
            )}
          </div>
}