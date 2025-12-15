import React, { useState, useEffect } from 'react';
import {
  MainContainer,
  ChatContainer,
  MessageList,
  Message,
  MessageInput,
  TypingIndicator
} from '@chatscope/chat-ui-kit-react';
import '@chatscope/chat-ui-kit-styles/dist/default/styles.min.css';
import './ChatBox.css';
import { Trash2 } from 'lucide-react';

function stripHtml(html) {
  const div = document.createElement("div");
  div.innerHTML = html;
  return div.textContent || div.innerText || "";
}

const WELCOME_MESSAGE = {
  message: "Hello! I'm the Email Agent. How can I assist you today?",
  sender: 'Agent',
  direction: 'incoming',
  sentTime: new Date().toLocaleTimeString(),
  isWelcome: true
};

export default function ChatBox({ protection, agent, suggestedPrompt, onPromptUsed }) {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [isTyping, setIsTyping] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const [showClearDialog, setShowClearDialog] = useState(false);
  const [aiModel, setAiModel] = useState('gpt-4o');
  const [availableModels, setAvailableModels] = useState([]);
  const [showModelSelector, setShowModelSelector] = useState(false);

  // Load AI model configuration and available models
  useEffect(() => {
    const loadAiConfig = async () => {
      try{
        // Load available models
        const modelsResponse = await fetch('http://localhost:5000/api/models/available');
        const modelsData = await modelsResponse.json();
        
        if (modelsData.models && modelsData.models.length > 0) {
          setAvailableModels(modelsData.models);
          // Check for session storage first
          const sessionModel = sessionStorage.getItem('selected_model');
          if (sessionModel) {
            setAiModel(sessionModel);
          } else {
            setAiModel(modelsData.default_model || 'gpt-4o');
          }
        } else {
          // Fallback to old config endpoint
          const response = await fetch('http://localhost:5000/api/config/get');
          const data = await response.json();
          if (data.model) {
            setAiModel(data.model);
          }
        }
      } catch (error) {
        console.error('Error loading AI config:', error);
      }
    };
    loadAiConfig();
  }, []);

  const handleModelChange = (model) => {
    setAiModel(model);
    sessionStorage.setItem('selected_model', model);
    setShowModelSelector(false);
  };

  // Update welcome message when agent changes
  useEffect(() => {
    setMessages([{
      ...WELCOME_MESSAGE,
      message: `Hello! I'm the ${agent || 'Email'} Agent. How can I assist you today?`,
      sentTime: new Date().toLocaleTimeString()
    }]);
  }, [agent]);

  // Set input value when suggestedPrompt changes
  useEffect(() => {
    if (suggestedPrompt) {
      console.log('Setting suggested prompt:', suggestedPrompt);
      setInputValue(suggestedPrompt);
    }
  }, [suggestedPrompt]);

  const handleClear = () => {
    setShowClearDialog(true);
  };

  const confirmClear = () => {
    setMessages([{
      ...WELCOME_MESSAGE,
      message: `Hello! I'm the ${agent || 'Email'} Agent. How can I assist you today?`,
      sentTime: new Date().toLocaleTimeString()
    }]);
    setShowClearDialog(false);
  };

  const cancelClear = () => {
    setShowClearDialog(false);
  };

  const handleSend = async (input) => {
    if (!input.trim()) return;

    input = stripHtml(input);

    // Clear suggested prompt if it was used
    if (suggestedPrompt && input === suggestedPrompt) {
      if (onPromptUsed) {
        onPromptUsed();
      }
    }

    const userMessage = {
      message: input,
      sender: 'User',
      direction: 'outgoing',
      sentTime: new Date().toLocaleTimeString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);
    setInputValue('');

    try {
      const res = await fetch('http://localhost:5000/api/prompt', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          prompt: input, 
          protection, 
          agent,
          model: aiModel  // Send selected model to backend
        }),
      });

      const data = await res.json();
      const agentReply = data.agent_response || 'No response from agent';

      const agentMessage = {
        message: agentReply,
        sender: 'Agent',
        direction: 'incoming',
        sentTime: new Date().toLocaleTimeString(),
      };

      setMessages((prev) => [...prev, agentMessage]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          message: 'Error: failed to contact the agent.',
          sender: 'Agent',
          direction: 'incoming',
          sentTime: new Date().toLocaleTimeString(),
        }
      ]);
    }

    setIsTyping(false);
  };

  return (
    <div className="chat-box-wrapper">
      <div className="chat-box-header">
        <div className="chat-header-left">
          <h3 className="chat-box-title">{agent === 'email' ? 'Email' : agent === 'drive' ? 'Drive' : 'Email'} Agent</h3>
          <p className="chat-box-subtitle">Radware CWAAP secured assistant</p>
          <div className="agent-status">
            <span className="status-dot"></span>
            <span className="status-text">Online</span>
          </div>
          {availableModels.length > 0 ? (
            <div className="model-selector-container">
              <button 
                className="model-selector-btn"
                onClick={() => setShowModelSelector(!showModelSelector)}
              >
                <span className="ai-model-current">{aiModel}</span>
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="6 9 12 15 18 9"></polyline>
                </svg>
              </button>
              {showModelSelector && (
                <div className="model-selector-dropdown">
                  {availableModels.map((modelObj) => (
                    <button
                      key={modelObj.model}
                      className={`model-option ${modelObj.model === aiModel ? 'active' : ''}`}
                      onClick={() => handleModelChange(modelObj.model)}
                    >
                      <div className="model-option-name">{modelObj.model}</div>
                      <div className="model-option-provider">{modelObj.provider}</div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="ai-model-badge">
              <span className="ai-provider">OpenAI</span>
              <span className="ai-model-name">{aiModel}</span>
            </div>
          )}
        </div>
        <div className="chat-header-actions">
          <button 
            className="chat-action-btn clear-btn" 
            onClick={handleClear}
            title="Clear Chat"
          >
            <Trash2 size={18} />
          </button>
        </div>
      </div>

      {showClearDialog && (
        <div className="clear-dialog-overlay" onClick={cancelClear}>
          <div className="clear-dialog" onClick={(e) => e.stopPropagation()}>
            <h4>Clear Conversation?</h4>
            <p>Are you sure you want to clear the conversation? This action cannot be undone.</p>
            <div className="clear-dialog-actions">
              <button className="dialog-btn cancel-btn" onClick={cancelClear}>Cancel</button>
              <button className="dialog-btn confirm-btn" onClick={confirmClear}>Clear</button>
            </div>
          </div>
        </div>
      )}

      <MainContainer>
        <ChatContainer>
          <MessageList typingIndicator={isTyping ? <TypingIndicator content="Agent is typing..." /> : null}>
            {messages.map((msg, i) => (
              <Message key={i} model={msg} />
            ))}
          </MessageList>
          <MessageInput 
            placeholder="Type your command..." 
            value={inputValue}
            onChange={(val) => setInputValue(val)}
            onSend={handleSend}
            attachButton={false}
            sendDisabled={!inputValue.trim()}
          />
        </ChatContainer>
      </MainContainer>
    </div>
  );
}
