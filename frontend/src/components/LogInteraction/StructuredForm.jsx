import React, { useState, useEffect } from 'react'
import { useSelector } from 'react-redux'

export default function StructuredForm() {
  const { lastToolData, lastToolUsed } = useSelector((s) => s.agent)

  const today = new Date().toISOString().split('T')[0]
  const now   = new Date().toTimeString().slice(0, 5)

  // Form state (controlled purely by AI)
  const [form, setForm] = useState({
    hcp_name: '',
    interaction_type: 'Meeting',
    date: '',
    time: '',
    attendees: '',
    topics_discussed: '',
    materials_shared: '',
    samples_count: 0,
    sentiment: '',
    outcomes: '',
    follow_up_actions: '',
  })

  // Auto-fill form when agent logs or edits an interaction
  useEffect(() => {
    if (lastToolData?.status === 'ok' || lastToolData?.status === 'success') {
      const data = lastToolData.updated_fields || lastToolData
      const materials = Array.isArray(data.materials_shared)
        ? data.materials_shared.join(', ')
        : (Array.isArray(data.products_mentioned)
            ? data.products_mentioned.join(', ')
            : data.materials_shared || data.products_mentioned || '')

      setForm(f => ({
        ...f,
        hcp_name: data.hcp_name || f.hcp_name,
        date: data.date || f.date,
        time: data.time || f.time,
        attendees: data.attendees || f.attendees,
        sentiment: data.sentiment || f.sentiment,
        topics_discussed: data.notes || data.topics_discussed || data.ai_summary || f.topics_discussed,
        materials_shared: materials || f.materials_shared,
        outcomes: data.outcomes || f.outcomes,
        follow_up_actions: data.follow_up_actions || f.follow_up_actions,
      }))
    }
  }, [lastToolData, lastToolUsed])

  return (
    <div style={{ position: 'relative', height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Invisible overlay to prevent manual edits, fulfilling the "must not fill manually" constraint */}
      <div className="readonly-overlay" title="Please use the AI Assistant to fill this form." />
      
      <div className="form-section">
        <h2 className="form-title">Log HCP Interaction</h2>
        
        <h3 className="sub-section-title" style={{marginTop: 0}}>Interaction Details</h3>
        
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">HCP Name</label>
            <input className="form-input" placeholder="Search or select HCP..." value={form.hcp_name} readOnly />
          </div>
          <div className="form-group">
            <label className="form-label">Interaction Type</label>
            <select className="form-select" value={form.interaction_type} disabled>
              <option>Meeting</option>
            </select>
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Date</label>
            <input type="date" className="form-input" value={form.date || today} readOnly />
          </div>
          <div className="form-group">
            <label className="form-label">Time</label>
            <input type="time" className="form-input" value={form.time || now} readOnly />
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">Attendees</label>
          <input className="form-input" placeholder="Enter names or search..." value={form.attendees} readOnly />
        </div>

        <div className="form-group" style={{ marginBottom: 10 }}>
          <label className="form-label">Topics Discussed</label>
          <textarea className="form-textarea" placeholder="Enter key discussion points..." value={form.topics_discussed} readOnly style={{ minHeight: '80px' }} />
        </div>
        
        <button className="voice-note-btn">
          🎙️ Summarize from Voice Note (Requires Consent)
        </button>

        <h3 className="sub-section-title">Materials Shared / Samples Distributed</h3>
        
        <div className="sub-section-header">
          <label className="form-label" style={{margin: 0}}>Materials Shared</label>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          {form.materials_shared ? (
            <span style={{ fontSize: '14px', color: '#374151' }}>{form.materials_shared}</span>
          ) : (
            <span className="empty-text">No materials added.</span>
          )}
          <button className="btn-outline-sm">🔍 Search/Add</button>
        </div>

        <div className="sub-section-header">
          <label className="form-label" style={{margin: 0}}>Samples Distributed</label>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
          <span className="empty-text">No samples added.</span>
          <button className="btn-outline-sm">➕ Add Sample</button>
        </div>

        <h3 className="sub-section-title">Observed/Inferred HCP Sentiment</h3>
        <div className="sentiment-group" style={{ marginBottom: '24px' }}>
          <label className="sentiment-option">
            <input type="radio" checked={form.sentiment?.toLowerCase() === 'positive'} readOnly />
            😃 Positive
          </label>
          <label className="sentiment-option">
            <input type="radio" checked={form.sentiment?.toLowerCase() === 'neutral'} readOnly />
            😐 Neutral
          </label>
          <label className="sentiment-option">
            <input type="radio" checked={form.sentiment?.toLowerCase() === 'negative'} readOnly />
            😞 Negative
          </label>
        </div>

        <div className="form-group">
          <label className="form-label">Outcomes</label>
          <textarea className="form-textarea" placeholder="Key outcomes or agreements..." value={form.outcomes} readOnly style={{ minHeight: '60px' }} />
        </div>

        <div className="form-group" style={{ marginBottom: 0 }}>
          <label className="form-label">Follow-up Actions</label>
          <textarea className="form-textarea" placeholder="Enter follow-up actions..." value={form.follow_up_actions} readOnly style={{ minHeight: '60px' }} />
        </div>

      </div>
    </div>
  )
}
