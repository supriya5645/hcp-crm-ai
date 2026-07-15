import React from 'react'
import { useLocation } from 'react-router-dom'

const titles = {
  '/dashboard':       { title: 'Dashboard',       sub: 'Overview of your HCP engagement activity' },
  '/log-interaction': { title: 'Log Interaction',  sub: 'Record and manage HCP interactions' },
  '/hcps':            { title: 'HCP Profiles',     sub: 'Healthcare Professional directory' },
  '/analytics':       { title: 'Analytics',        sub: 'Engagement insights and trends' },
  '/insights':        { title: 'AI Insights',      sub: 'LangGraph-powered intelligence' },
}

export default function TopBar() {
  const location = useLocation()
  const page = titles[location.pathname] || { title: 'HCP CRM AI', sub: '' }

  return (
    <header className="topbar">
      <div>
        <div className="topbar-title">{page.title}</div>
        <div className="topbar-subtitle">{page.sub}</div>
      </div>

      <div className="topbar-actions">
        <div className="status-badge">
          <div className="status-dot" />
          <span>AI Agent Active</span>
        </div>
        <button className="btn-icon" id="btn-notifications" title="Notifications">🔔</button>
        <button className="btn-icon" id="btn-help" title="Help">❓</button>
      </div>
    </header>
  )
}
