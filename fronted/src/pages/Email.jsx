import { useState } from 'react';
import { Link } from 'react-router-dom';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function Email() {
  const [formData, setFormData] = useState({
    recipient: '',
    purpose: '',
    keyPoints: '',
    emailType: 'general',
  });

  const [draft, setDraft] = useState(null);
  const [loading, setLoading] = useState(false);
  const [userId] = useState('user-' + Math.random().toString(36).substr(2, 9));
  const [tenantId] = useState('default-tenant');

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const generateDraft = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const keyPointsArray = formData.keyPoints
        .split('\n')
        .filter(point => point.trim())
        .map(point => point.trim());

      const response = await fetch(`${API_URL}/api/email/draft`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tenant_id: tenantId,
          from_user_id: userId,
          recipient: formData.recipient,
          purpose: formData.purpose,
          key_points: keyPointsArray,
          email_type: formData.emailType,
        }),
      });

      const data = await response.json();
      setDraft(data);
    } catch (error) {
      console.error('Error generating draft:', error);
      alert('Failed to generate email draft');
    } finally {
      setLoading(false);
    }
  };

  const sendEmail = async () => {
    if (!draft) return;

    try {
      const response = await fetch(`${API_URL}/api/email/send`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email_id: draft.email_id,
        }),
      });

      const data = await response.json();
      if (data.status === 'sent') {
        alert('Email sent successfully!');
        setDraft(null);
        setFormData({
          recipient: '',
          purpose: '',
          keyPoints: '',
          emailType: 'general',
        });
      } else {
        alert('Failed to send email');
      }
    } catch (error) {
      console.error('Error sending email:', error);
      alert('Failed to send email');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-950 to-black text-white">
      {/* Navigation */}
      <nav className="border-b border-slate-800 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <Link to="/" className="text-2xl font-bold text-blue-400">AI Corporate Agent</Link>
          <div className="flex gap-4">
            <Link to="/chat" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Chat</Link>
            <Link to="/dashboard" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Dashboard</Link>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <h1 className="text-4xl font-bold mb-8">Email Assistant</h1>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Form */}
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-8">
            <h2 className="text-2xl font-bold mb-6">Generate Email Draft</h2>
            
            <form onSubmit={generateDraft} className="space-y-4">
              <div>
                <label className="block text-sm font-semibold mb-2">Recipient Email</label>
                <input
                  type="email"
                  name="recipient"
                  value={formData.recipient}
                  onChange={handleInputChange}
                  placeholder="customer@example.com"
                  required
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">Email Type</label>
                <select
                  name="emailType"
                  value={formData.emailType}
                  onChange={handleInputChange}
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-blue-500"
                >
                  <option value="general">General Inquiry</option>
                  <option value="meeting">Meeting Reminder</option>
                  <option value="announcement">Announcement</option>
                  <option value="followup">Follow-up</option>
                  <option value="feedback">Feedback</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">Purpose</label>
                <input
                  type="text"
                  name="purpose"
                  value={formData.purpose}
                  onChange={handleInputChange}
                  placeholder="e.g., Schedule meeting, Send quarterly report..."
                  required
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">Key Points (one per line)</label>
                <textarea
                  name="keyPoints"
                  value={formData.keyPoints}
                  onChange={handleInputChange}
                  placeholder="Point 1&#10;Point 2&#10;Point 3"
                  rows="4"
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 px-6 py-3 rounded-lg font-semibold transition"
              >
                {loading ? 'Generating...' : 'Generate Draft'}
              </button>
            </form>
          </div>

          {/* Draft Preview */}
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-8">
            <h2 className="text-2xl font-bold mb-6">
              {draft ? 'Email Preview' : 'Draft Preview'}
            </h2>

            {draft ? (
              <div className="space-y-4">
                <div className="bg-slate-700 p-4 rounded-lg">
                  <p className="text-xs text-slate-400 mb-2">TO:</p>
                  <p className="font-semibold">{draft.recipient}</p>
                </div>

                <div className="bg-slate-700 p-4 rounded-lg">
                  <p className="text-xs text-slate-400 mb-2">SUBJECT:</p>
                  <p className="font-semibold">{draft.subject}</p>
                </div>

                <div className="bg-slate-700 p-4 rounded-lg">
                  <p className="text-xs text-slate-400 mb-2">MESSAGE:</p>
                  <p className="whitespace-pre-wrap text-sm leading-relaxed">{draft.body}</p>
                </div>

                <div className="flex gap-2">
                  <button
                    onClick={sendEmail}
                    className="flex-1 bg-green-600 hover:bg-green-700 px-4 py-2 rounded-lg font-semibold transition"
                  >
                    Send Email
                  </button>
                  <button
                    onClick={() => setDraft(null)}
                    className="flex-1 bg-slate-700 hover:bg-slate-600 px-4 py-2 rounded-lg font-semibold transition"
                  >
                    Discard
                  </button>
                </div>

                <div className="bg-blue-900 border border-blue-700 p-3 rounded-lg text-sm">
                  <p className="text-yellow-300 font-semibold mb-1">Note:</p>
                  <p>This email was AI-generated. Please review for accuracy and tone before sending.</p>
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-center h-full text-center text-slate-400">
                <div>
                  <p className="text-lg mb-2">No draft yet</p>
                  <p className="text-sm">Fill out the form and generate a draft to preview it here</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Tips */}
        <div className="mt-12 bg-slate-800 border border-slate-700 rounded-lg p-8">
          <h3 className="text-xl font-bold mb-4">Tips for Better Email Drafts</h3>
          <ul className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-slate-300">
            <li>✓ Be specific about your purpose</li>
            <li>✓ List key points clearly, one per line</li>
            <li>✓ Choose the appropriate email type</li>
            <li>✓ Review the generated draft before sending</li>
            <li>✓ Always verify recipient email address</li>
            <li>✓ Add personal touches after generation</li>
          </ul>
        </div>
      </div>
    </div>
  );
}
