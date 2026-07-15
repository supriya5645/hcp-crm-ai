import React, { useState } from 'react'
import { useDispatch } from 'react-redux'
import { updateInteraction } from '../../store/interactionSlice'

export default function EditInteractionModal({ interaction, onClose }) {
  const dispatch = useDispatch()
  const [form, setForm] = useState({
    interaction_type: interaction.interaction_type || 'Meeting',
    date: interaction.date || '',
    topics_discussed: interaction.topics_discussed || '',
    sentiment: interaction.sentiment || 'Neutral',
    outcomes: interaction.outcomes || '',
    follow_up_actions: interaction.follow_up_actions || '',
  })
  const [loading, setLoading] = useState(false)

  const set = (k) => (e) => setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await dispatch(updateInteraction({ id: interaction.id, data: form })).unwrap()
      onClose()
    } catch (e) {
      alert('Failed to update')
    }
    setLoading(false)
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">Edit Interaction #{interaction.id}</div>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit} className="form-fields">
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Type</label>
              <select className="form-select" value={form.interaction_type} onChange={set('interaction_type')}>
                <option>Meeting</option>
                <option>Call</option>
                <option>Email</option>
                <option>Virtual Meeting</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Date</label>
              <input type="date" className="form-input" value={form.date} onChange={set('date')} />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Sentiment</label>
            <div className="sentiment-group">
              {['Positive', 'Neutral', 'Negative'].map(s => (
                <React.Fragment key={s}>
                  <input type="radio" name="edit-sentiment" id={`es-${s}`} value={s} className="sentiment-option"
                    checked={form.sentiment === s} onChange={() => setForm(f => ({ ...f, sentiment: s }))} />
                  <label htmlFor={`es-${s}`} className={`sentiment-label ${s.toLowerCase()}`}>{s}</label>
                </React.Fragment>
              ))}
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Topics</label>
            <textarea className="form-textarea" value={form.topics_discussed} onChange={set('topics_discussed')} />
          </div>

          <div className="form-group">
            <label className="form-label">Follow-up</label>
            <textarea className="form-textarea" value={form.follow_up_actions} onChange={set('follow_up_actions')} />
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '16px' }}>
            <button type="button" className="btn btn-ghost" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
