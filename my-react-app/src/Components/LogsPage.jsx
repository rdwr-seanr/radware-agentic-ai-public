import { useEffect, useRef, useState } from "react";
import "./LogsPage.css";

export default function LogsPage({ onBack }) {
  const [logs, setLogs] = useState("");
  const bottomRef = useRef(null);

 
  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await fetch("http://localhost:5000/api/logs?tail=1000");
        setLogs(await res.text());
      } catch (err) {
        setLogs(`Failed to fetch logs\n${err}`);
      }
    };
    fetchLogs();
    const id = setInterval(fetchLogs, 2000);
    return () => clearInterval(id);
  }, []);

 
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "auto" });
  }, [logs]);

  return (
    <div className="logs-page">
      <header className="logs-header">
        <button className="back-btn" onClick={onBack}>
          ← Back
        </button>
        <h2 className="logs-title">Application Logs</h2>
      </header>

      <pre className="logs-window">
        {logs}
        <span ref={bottomRef} />
      </pre>
    </div>
  );
}
