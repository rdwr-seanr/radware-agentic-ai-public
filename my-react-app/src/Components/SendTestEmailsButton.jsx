import React, { useState } from 'react';
import './SendTestEmailsButton.css';

export default function SendTestEmailsButton({ top = '100px', left = '770px' }) {
  const [isSending, setIsSending] = useState(false);

  const handleClick = async () => {
    setIsSending(true);
    try {
      const res = await fetch('http://localhost:5000/api/send-test-emails', {
        method: 'POST',
      });
      const data = await res.json();
      console.log('Test emails sent:', data.message);
    } catch (err) {
      console.error('Failed to send test emails', err);
      alert('Failed to send test emails.');
    } finally {
      setIsSending(false);
    }
  };

  return (
    <button
      className={`send-test-emails-btn ${isSending ? 'sending' : ''}`}
      style={{ top, left }}
      onClick={handleClick}
      disabled={isSending}
    >
      {isSending ? 'Sending...' : 'Send Test Emails'}
    </button>
  );
}
