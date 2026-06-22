import { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function Chat() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [userId] = useState('user-' + Math.random().toString(36).substr(2, 9));
  const [tenantId] = useState('default-tenant');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = {
      id: Math.random(),
      text: input,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/chat/send`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tenant_id: tenantId,
          user_id: userId,
          message: input,
        }),
      });

      const data = await response.json();

      const aiMessage = {
        id: Math.random(),
        text: data.ai_response,
        sender: 'ai',
        intent: data.intent,
        confidence: data.confidence,
        escalated: data.should_escalate,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, aiMessage]);

      if (data.should_escalate) {
        setMessages(prev => [...prev, {
          id: Math.random(),
          text: `[ESCALATED] This message has been marked for human review: ${data.escalation_reason}`,
          sender: 'system',
          timestamp: new Date(),
        }]);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      setMessages(prev => [...prev, {
        id: Math.random(),
        text: 'Error: Failed to send message. Please try again.',
        sender: 'system',
        timestamp: new Date(),
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-950 to-black text-white">
      {/* Navigation */}
      <nav className="border-b border-slate-800 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <Link to="/" className="text-2xl font-bold text-blue-400">AI Corporate Agent</Link>
          <div className="flex gap-4">
            <Link to="/dashboard" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Dashboard</Link>
            <Link to="/email" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Email</Link>
          </div>
        </div>
      </nav>

      {/* Chat Container */}
      <div className="max-w-4xl mx-auto h-screen flex flex-col">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 && (
            <div className="flex items-center justify-center h-full">
              <div className="text-center">
                <h2 className="text-3xl font-bold mb-4 text-slate-400">Start a Conversation</h2>
                <p className="text-slate-500 mb-6">Ask questions, request support, or discuss business matters</p>
                <div className="space-y-2 text-left max-w-md mx-auto">
                  <p className="text-blue-400">Example messages:</p>
                  <ul className="text-slate-400 space-y-1">
                    <li>• "I need help with a refund"</li>
                    <li>• "Schedule a meeting next week"</li>
                    <li>• "What's the status of my order?"</li>
                  </ul>
                </div>
              </div>
            </div>
          )}
          
          {messages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-xs lg:max-w-md px-4 py-3 rounded-lg ${
                msg.sender === 'user' ? 'bg-blue-600' :
                msg.sender === 'system' ? 'bg-red-900 border border-red-700' :
                'bg-slate-800 border border-slate-700'
              }`}>
                <p className="text-sm">{msg.text}</p>
                {msg.intent && (
                  <div className="text-xs mt-2 opacity-75">
                    Intent: {msg.intent} ({(msg.confidence * 100).toFixed(0)}%)
                  </div>
                )}
                {msg.escalated && (
                  <div className="text-xs mt-2 text-yellow-400 font-semibold">
                    [ESCALATED TO SUPPORT]
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="flex justify-start">
              <div className="bg-slate-800 px-4 py-3 rounded-lg">
                <div className="flex space-x-2">
                  <div className="h-2 w-2 bg-blue-400 rounded-full animate-bounce"></div>
                  <div className="h-2 w-2 bg-blue-400 rounded-full animate-bounce delay-100"></div>
                  <div className="h-2 w-2 bg-blue-400 rounded-full animate-bounce delay-200"></div>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Input Form */}
        <div className="border-t border-slate-800 p-6 bg-slate-900">
          <form onSubmit={sendMessage} className="flex gap-4">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your message..."
              className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 px-6 py-3 rounded-lg font-semibold transition"
            >
              Send
            </button>
          </form>
          <p className="text-xs text-slate-500 mt-2">
            User ID: {userId} | Tenant: {tenantId}
          </p>
        </div>
      </div>
    </div>
  );
}
