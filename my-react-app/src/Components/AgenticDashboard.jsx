// import React from "react";
// import ChatBox from "./ChatBox";
// import InboxViewer from "./InboxViewer";
// import AttackButtons from "./AttackButtons";
// import ProtectionToggle from "./ProtectionToggle"

// export default function AgenticDashboard({protection}) {
//   return (
//     <div style={{ display: "flex", height: "100vh", padding: "20px", gap: "20px" }}>
      
//       {/* Left Pane - Inbox */}
//       <div style={{ flex: "1", border: "1px solid #ddd", borderRadius: "8px", padding: "16px", overflow: "auto" }}>
//         <InboxViewer />
//       </div>

//       {/* Right Pane - Chat */}
//       <div style={{ flex: "1", border: "1px solid #ddd", borderRadius: "8px", padding: "16px", overflow: "auto" }}>
//         <ChatBox protection={true} agent="Agent-1" />
//       </div>

//       <div style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "20px" }}>
//         {/* <ProtectionToggle enabled={protection} onToggle={toggleProtection} /> */}
//         <AttackButtons />
//       </div>


//       {/* Floating Attack Buttons
//       <div style={{ position: "fixed", top: "20px", right: "20px", zIndex: 1000 }}>
//         <AttackButtons />
//       </div> */}
//     </div>
//   );
// }
