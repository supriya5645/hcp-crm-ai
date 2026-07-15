import React from 'react'
import { useNavigate, useLocation } from 'react-router-dom'

const navItems = [
  { icon: '⬛', label: 'Dashboard',       path: '/dashboard' },
  { icon: '📋', label: 'Log Interaction', path: '/log-interaction', badge: 'New' },
  { icon: '👥', label: 'HCP Profiles',    path: '/hcps' },
  { icon: '📊', label: 'Analytics',       path: '/analytics' },
  { icon: '🤖', label: 'AI Insights',     path: '/insights' },
]

export default function Sidebar() {
  const navigate = useNavigate()
  const location = useLocation()

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="logo-mark">
          <div className="logo-icon">💊</div>
          <div>
            <div className="logo-text">HCP CRM AI</div>
            <div className="logo-sub">Life Sciences Field CRM</div>
          </div>
        </div>
      </div>

      <nav className="sidebar-nav">
        <div className="nav-section-label">Main</div>
        {navItems.map((item) => (
          <button
            key={item.path}
            className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
            onClick={() => navigate(item.path)}
            id={`nav-${item.label.toLowerCase().replace(' ', '-')}`}
          >
            <span className="nav-icon">{item.icon}</span>
            <span>{item.label}</span>
            {item.badge && <span className="nav-badge">{item.badge}</span>}
          </button>
        ))}

        <div className="nav-section-label">Tools</div>
        <button className="nav-item" id="nav-reports">
          <span className="nav-icon">📁</span>
          <span>Reports</span>
        </button>
        <button className="nav-item" id="nav-settings">
          <span className="nav-icon">⚙️</span>
          <span>Settings</span>
        </button>
      </nav>

      <div className="sidebar-footer">
        <div className="user-card">
          <div className="user-avatar">JR</div>
          <div>
            <div className="user-name">John Rep</div>
            <div className="user-role">Field Representative</div>
          </div>
        </div>
      </div>
    </aside>
  )
}
