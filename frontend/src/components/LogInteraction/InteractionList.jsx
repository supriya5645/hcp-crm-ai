import React, { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { deleteInteraction } from '../../store/interactionSlice'
import EditInteractionModal from './EditInteractionModal'

const sentimentClass = (s) => {
  if (s === 'Positive') return 'badge badge-positive'
  if (s === 'Negative') return 'badge badge-negative'
  return 'badge badge-neutral'
}

const typeIcon = (t) => {
  if (t === 'Call') return '📞'
  if (t === 'Email') return '📧'
  if (t === 'Virtual Meeting') return '💻'
  return '🤝'
}

export default function InteractionList() {
  const dispatch = useDispatch()
  const { items, loading } = useSelector((s) => s.interactions)
  const [editItem, setEditItem] = useState(null)
  const [search, setSearch] = useState('')

  const filtered = items.filter(i =>
    !search ||
    i.hcp_name?.toLowerCase().includes(search.toLowerCase()) ||
    i.interaction_type?.toLowerCase().includes(search.toLowerCase()) ||
    i.topics_discussed?.toLowerCase().includes(search.toLowerCase())
  )

  const handleDelete = async (id, e) => {
    e.stopPropagation()
    if (window.confirm('Delete this interaction?')) {
      await dispatch(deleteInteraction(id))
    }
  }

  if (loading) {
    return (
      <div className="loading-overlay">
        <div className="spinner" style={{ width: '32px', height: '32px' }} />
        Loading interactions...
      </div>
    )
  }

  return (
    <div>
      {/* Search Bar */}
      <div style={{ marginBottom: '16px' }}>
        <input
          id="search-interactions"
          type="text"
          className="form-input"
          placeholder="🔍 Search by HCP name, type, topics..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{ maxWidth: '400px' }}
        />
      </div>

      {filtered.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">📋</div>
          <div className="empty-title">{search ? 'No matching interactions' : 'No interactions yet'}</div>
          <div className="empty-sub">Log interactions using the form or AI chat to see them here.</div>
        </div>
      ) : (
        <div className="interaction-list">
          {filtered.map((item) => (
            <div key={item.id} className="interaction-card" id={`interaction-${item.id}`}>
              <div className="interaction-card-header">
                <div>
                  <div className="interaction-hcp">
                    {typeIcon(item.interaction_type)} {item.hcp_name || `HCP #${item.hcp_id}`}
                  </div>
                  <div className="interaction-meta">
                    <span>📅 {item.date}</span>
                    <span>•</span>
                    <span>{item.interaction_type}</span>
                    {item.time && <><span>•</span><span>🕐 {item.time}</span></>}
                    {item.rep_name && <><span>•</span><span>👤 {item.rep_name}</span></>}
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span className={sentimentClass(item.sentiment)}>{item.sentiment}</span>
                  <button
                    className="btn btn-outline btn-sm"
                    id={`btn-edit-${item.id}`}
                    onClick={(e) => { e.stopPropagation(); setEditItem(item) }}
                  >✏️</button>
                  <button
                    className="btn btn-danger btn-sm"
                    id={`btn-delete-${item.id}`}
                    onClick={(e) => handleDelete(item.id, e)}
                  >🗑️</button>
                </div>
              </div>

              {item.ai_summary && (
                <div className="ai-summary-box" style={{ marginTop: '10px' }}>
                  <div className="ai-summary-label">✨ AI Summary</div>
                  <div className="ai-summary-text">{item.ai_summary}</div>
                </div>
              )}

              <div className="interaction-footer">
                <div className="interaction-tags">
                  {item.interaction_type && <span className="badge badge-primary">{item.interaction_type}</span>}
                  {item.samples_shared && <span className="badge badge-accent">💊 {item.samples_shared}</span>}
                  {item.products_mentioned && (
                    <span className="badge badge-primary" title={item.products_mentioned}>
                      🔬 Products: {
                        (() => { try { return JSON.parse(item.products_mentioned).join(', ') } catch { return item.products_mentioned } })()
                      }
                    </span>
                  )}
                </div>
                <span className="text-xs text-muted">#{item.id}</span>
              </div>

              {item.follow_up_actions && (
                <div style={{ marginTop: '10px', fontSize: '12px', color: 'var(--text-muted)' }}>
                  <strong style={{ color: 'var(--accent)' }}>Follow-up:</strong> {item.follow_up_actions.slice(0, 100)}
                  {item.follow_up_actions.length > 100 ? '...' : ''}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {editItem && (
        <EditInteractionModal
          interaction={editItem}
          onClose={() => setEditItem(null)}
        />
      )}
    </div>
  )
}
