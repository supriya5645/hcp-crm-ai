import React, { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { useNavigate } from 'react-router-dom'
import { fetchInteractions } from '../store/interactionSlice'
import { fetchHCPs } from '../store/hcpSlice'

export default function Dashboard() {
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const { items: interactions } = useSelector((s) => s.interactions)
  const { items: hcps }         = useSelector((s) => s.hcps)

  useEffect(() => {
    dispatch(fetchInteractions())
    dispatch(fetchHCPs())
  }, [dispatch])

  const totalInteractions = interactions.length
  const positiveCount     = interactions.filter(i => i.sentiment === 'Positive').length
  const thisWeek          = interactions.filter(i => {
    const d = new Date(i.date)
    const now = new Date()
    const weekAgo = new Date(now - 7 * 86400000)
    return d >= weekAgo
  }).length
  const sentimentRate = totalInteractions > 0
    ? Math.round((positiveCount / totalInteractions) * 100)
    : 0

  const recentInteractions = [...interactions].slice(0, 5)

  const sentimentClass = (s) => {
    if (s === 'Positive') return 'badge badge-positive'
    if (s === 'Negative') return 'badge badge-negative'
    return 'badge badge-neutral'
  }

  return (
    <div>
      {/* Stats Grid */}
      <div className="dashboard-grid">
        {[
          { icon: '🏥', value: hcps.length,        label: 'Total HCPs',         change: '+3 this month',  cls: 'stat-up' },
          { icon: '📋', value: totalInteractions,   label: 'Interactions Logged', change: `+${thisWeek} this week`, cls: 'stat-up' },
          { icon: '😊', value: `${sentimentRate}%`, label: 'Positive Sentiment', change: 'Engagement score',  cls: 'stat-up' },
          { icon: '🤖', value: '5',                 label: 'AI Tools Active',    change: 'LangGraph Agent',   cls: 'stat-up' },
        ].map((s, i) => (
          <div className="stat-card" key={i}>
            <div className="stat-icon">{s.icon}</div>
            <div className="stat-value">{s.value}</div>
            <div className="stat-label">{s.label}</div>
            <div className={`stat-change ${s.cls}`}>↑ {s.change}</div>
          </div>
        ))}
      </div>

      {/* Content Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 320px', gap: '20px' }}>
        {/* Recent Interactions */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h2 style={{ fontSize: '16px', fontWeight: '700' }}>Recent Interactions</h2>
            <button
              className="btn btn-primary btn-sm"
              onClick={() => navigate('/log-interaction')}
              id="btn-log-new"
            >
              + Log New
            </button>
          </div>

          {recentInteractions.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <div className="empty-title">No interactions yet</div>
              <div className="empty-sub">Start logging HCP interactions to see them here.</div>
              <button className="btn btn-primary mt-3" onClick={() => navigate('/log-interaction')}>
                Log First Interaction
              </button>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {recentInteractions.map((item) => (
                <div key={item.id} className="interaction-card" onClick={() => navigate('/log-interaction')}>
                  <div className="interaction-card-header">
                    <div>
                      <div className="interaction-hcp">{item.hcp_name || `HCP #${item.hcp_id}`}</div>
                      <div className="interaction-meta">
                        <span>📅 {item.date}</span>
                        <span>•</span>
                        <span>{item.interaction_type}</span>
                      </div>
                    </div>
                    <span className={sentimentClass(item.sentiment)}>{item.sentiment}</span>
                  </div>
                  {item.ai_summary && (
                    <div className="interaction-summary">{item.ai_summary.slice(0, 120)}...</div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* AI Tools Panel */}
        <div>
          <div className="card">
            <h3 style={{ fontSize: '14px', fontWeight: '700', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span>🤖</span> LangGraph Tools
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {[
                { name: 'log_interaction',        icon: '📝', desc: 'Capture & AI-summarise interactions',      model: 'gemma2-9b-it' },
                { name: 'edit_interaction',       icon: '✏️', desc: 'Modify records via natural language',     model: 'gemma2-9b-it' },
                { name: 'search_hcp_profile',     icon: '🔍', desc: 'Find HCPs by name/specialty/territory',  model: 'DB Query' },
                { name: 'get_interaction_history',icon: '📊', desc: 'History + trend analysis',               model: 'llama-3.3-70b' },
                { name: 'suggest_next_action',    icon: '💡', desc: 'AI next-best-action recommendations',    model: 'gemma2-9b-it' },
              ].map((tool) => (
                <div key={tool.name} style={{
                  padding: '10px 12px',
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-color)',
                  borderRadius: 'var(--radius-sm)',
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                    <span>{tool.icon}</span>
                    <span style={{ fontSize: '13px', fontWeight: '600', color: 'var(--text-primary)' }}>{tool.name}</span>
                  </div>
                  <div style={{ fontSize: '11px', color: 'var(--text-muted)', marginBottom: '4px' }}>{tool.desc}</div>
                  <span className="badge badge-accent" style={{ fontSize: '10px' }}>{tool.model}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
