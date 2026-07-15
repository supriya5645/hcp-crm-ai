import React, { useEffect } from 'react'
import { useDispatch } from 'react-redux'
import { fetchInteractions } from '../../store/interactionSlice'
import { fetchHCPs } from '../../store/hcpSlice'
import StructuredForm from './StructuredForm'
import ChatPanel from '../ChatInterface/ChatPanel'

export default function LogInteractionPage() {
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(fetchInteractions())
    dispatch(fetchHCPs())
  }, [dispatch])

  return (
    <div className="log-interaction-layout">
      {/* Left: Structured Form (Controlled by AI) */}
      <div className="log-form-panel">
        <StructuredForm />
      </div>

      {/* Right: AI Chat Panel */}
      <div className="log-chat-panel">
        <ChatPanel />
      </div>
    </div>
  )
}
