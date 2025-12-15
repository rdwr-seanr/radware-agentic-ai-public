import React from "react";
import "./ProtectionToggle.css";

export default function ProtectionToggle({ enabled, onToggle }) {
  return (
    <div
      className="toggle-wrapper" 
      onClick={onToggle}
    >
      <span className="label">Agentic&nbsp;Protection</span>
      <div className={`toggle ${enabled ? "enabled" : "disabled"}`}>
        <div className="knob" />
      </div>
      
    </div>
  );
}
