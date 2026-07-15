import React, { useEffect, useRef } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import ChatMessage from './ChatMessage'
import ChatInput from './ChatInput'
import { sendChatMessage, addUserMessage } from '../../store/agentSlice'

export default function ChatPanel() {
  const dispatch = useDispatch()
  const { messages, loading, sessionId } = useSelector((s) => s.agent)
  const scrollRef = useRef(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages, loading])

  const handleSend = (text) => {
    dispatch(addUserMessage(text))
    dispatch(sendChatMessage({ message: text, session_id: sessionId }))
  }

  // Prepend the initial system message if messages array is empty
  const displayMessages = messages.length > 0 ? messages : []

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div className="chat-header">
        <div className="chat-header-title">
          🤖 AI Assistant
        </div>
        <div className="chat-header-sub">Log Interaction details here via chat</div>
      </div>

      <div className="chat-messages" ref={scrollRef}>
        
        {/* Initial Static Message matching screenshot */}
        <div className="chat-msg system">
          <div className="chat-bubble">
            Log interaction details here (e.g., "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure") or ask for help.
          </div>
        </div>

        {displayMessages.map((m, i) => (
          <ChatMessage key={i} msg={m} />
        ))}

        {loading && (
          <div className="chat-msg system" style={{opacity: 0.7}}>
            <div className="chat-bubble">
              Thinking...
            </div>
          </div>
        )}
      </div>

      <ChatInput onSend={handleSend} disabled={loading} />
    </div>
  )
}
