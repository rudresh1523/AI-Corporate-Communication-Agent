import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-950 to-black text-white">
      {/* Navigation */}
      <nav className="border-b border-slate-800 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="text-2xl font-bold text-blue-400">AI Corporate Agent</div>
          <div className="flex gap-4">
            <Link to="/chat" className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700">Chat</Link>
            <Link to="/dashboard" className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600">Dashboard</Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center">
          <h1 className="text-6xl font-bold mb-6 bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
            AI Corporate Communication Agent
          </h1>
          <p className="text-xl text-slate-400 mb-8 max-w-2xl mx-auto">
            Transform enterprise communication with generative AI. Automate customer support, internal communications, email drafting, and smart workflow automation.
          </p>
          <div className="flex justify-center gap-4">
            <Link to="/chat" className="px-8 py-3 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold transition">
              Start Chatting
            </Link>
            <Link to="/dashboard" className="px-8 py-3 border border-blue-400 text-blue-400 hover:bg-blue-400 hover:text-slate-950 rounded-lg font-semibold transition">
              View Dashboard
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-20">
          {[
            { title: 'Real-time Chat', desc: 'AI-powered conversations with intent detection' },
            { title: 'Email Automation', desc: 'Smart email drafting and sending' },
            { title: 'Smart Replies', desc: '3 intelligent reply options' },
            { title: 'Workflow Automation', desc: 'Trigger-based automatic actions' },
          ].map((feature, i) => (
            <div key={i} className="bg-slate-800 p-6 rounded-lg border border-slate-700 hover:border-blue-500 transition">
              <h3 className="text-lg font-bold text-blue-400 mb-2">{feature.title}</h3>
              <p className="text-slate-400">{feature.desc}</p>
            </div>
          ))}
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-20 bg-slate-800 p-8 rounded-lg border border-slate-700">
          <div className="text-center">
            <div className="text-4xl font-bold text-blue-400 mb-2">100%</div>
            <p className="text-slate-400">Professional Tone</p>
          </div>
          <div className="text-center">
            <div className="text-4xl font-bold text-cyan-400 mb-2">Real-time</div>
            <p className="text-slate-400">WebSocket Support</p>
          </div>
          <div className="text-center">
            <div className="text-4xl font-bold text-blue-400 mb-2">Multi-tenant</div>
            <p className="text-slate-400">Architecture</p>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-slate-800 mt-20 py-8">
        <div className="max-w-7xl mx-auto px-4 text-center text-slate-500">
          <p>AI Corporate Communication Agent v1.0.0 | Powered by FastAPI + React</p>
        </div>
      </footer>
    </div>
  );
}
