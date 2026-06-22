import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [escalations, setEscalations] = useState([]);
  const [emails, setEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [tenantId] = useState('default-tenant');

  useEffect(() => {
    fetchDashboardData();
    const interval = setInterval(fetchDashboardData, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [statsRes, escalationsRes, emailsRes] = await Promise.all([
        fetch(`${API_URL}/api/admin/dashboard?tenant_id=${tenantId}`),
        fetch(`${API_URL}/api/admin/escalations?tenant_id=${tenantId}&resolved=false`),
        fetch(`${API_URL}/api/admin/emails?tenant_id=${tenantId}`),
      ]);

      const [statsData, escalationsData, emailsData] = await Promise.all([
        statsRes.json(),
        escalationsRes.json(),
        emailsRes.json(),
      ]);

      setStats(statsData);
      setEscalations(escalationsData.escalations || []);
      setEmails(emailsData.emails || []);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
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
            <Link to="/chat" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Chat</Link>
            <Link to="/email" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Email</Link>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <h1 className="text-4xl font-bold mb-8">Admin Dashboard</h1>

        {/* Stats Grid */}
        {stats ? (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-12">
            <StatCard 
              title="Total Chats" 
              value={stats.total_chats} 
              icon="💬"
              color="blue"
            />
            <StatCard 
              title="Pending Escalations" 
              value={stats.pending_escalations} 
              icon="⚠️"
              color="yellow"
            />
            <StatCard 
              title="Sent Emails" 
              value={stats.sent_emails} 
              icon="📧"
              color="green"
            />
            <StatCard 
              title="Active Users" 
              value={stats.active_users} 
              icon="👥"
              color="purple"
            />
          </div>
        ) : (
          <div className="text-center py-8">Loading...</div>
        )}

        {/* Two Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Escalations */}
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-4">Pending Escalations</h2>
            <div className="space-y-4 max-h-96 overflow-y-auto">
              {escalations.length > 0 ? (
                escalations.map((esc) => (
                  <div key={esc.id} className="bg-slate-700 p-4 rounded-lg border-l-4 border-red-500">
                    <div className="flex justify-between items-start mb-2">
                      <span className={`px-2 py-1 rounded text-xs font-semibold ${
                        esc.priority === 'critical' ? 'bg-red-600' :
                        esc.priority === 'high' ? 'bg-orange-600' :
                        'bg-yellow-600'
                      }`}>
                        {esc.priority.toUpperCase()}
                      </span>
                      <span className="text-xs text-slate-400">
                        {new Date(esc.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    <p className="font-semibold mb-1">{esc.reason}</p>
                    <p className="text-sm text-slate-400">ID: {esc.id}</p>
                  </div>
                ))
              ) : (
                <p className="text-slate-400 text-center py-8">No pending escalations</p>
              )}
            </div>
          </div>

          {/* Recent Emails */}
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-4">Recent Emails</h2>
            <div className="space-y-4 max-h-96 overflow-y-auto">
              {emails.length > 0 ? (
                emails.slice(0, 10).map((email) => (
                  <div key={email.id} className="bg-slate-700 p-4 rounded-lg border-l-4 border-blue-500">
                    <div className="flex justify-between items-start mb-2">
                      <span className={`px-2 py-1 rounded text-xs font-semibold ${
                        email.status === 'sent' ? 'bg-green-600' :
                        email.status === 'draft' ? 'bg-blue-600' :
                        'bg-red-600'
                      }`}>
                        {email.status.toUpperCase()}
                      </span>
                      <span className="text-xs text-slate-400">
                        {new Date(email.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    <p className="font-semibold text-sm mb-1 truncate">{email.subject}</p>
                    <p className="text-xs text-slate-400">To: {email.recipient}</p>
                  </div>
                ))
              ) : (
                <p className="text-slate-400 text-center py-8">No emails</p>
              )}
            </div>
          </div>
        </div>

        {/* Last Updated */}
        <div className="mt-8 text-center text-slate-500 text-sm">
          {stats && <p>Last updated: {new Date(stats.timestamp).toLocaleTimeString()}</p>}
          <p>Auto-refreshing every 5 seconds</p>
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, icon, color }) {
  const colorMap = {
    blue: 'bg-blue-900 border-blue-700 text-blue-400',
    yellow: 'bg-yellow-900 border-yellow-700 text-yellow-400',
    green: 'bg-green-900 border-green-700 text-green-400',
    purple: 'bg-purple-900 border-purple-700 text-purple-400',
  };

  return (
    <div className={`border rounded-lg p-6 ${colorMap[color]}`}>
      <div className="text-3xl mb-2">{icon}</div>
      <p className="text-slate-400 text-sm mb-1">{title}</p>
      <p className="text-3xl font-bold">{value}</p>
    </div>
  );
}
