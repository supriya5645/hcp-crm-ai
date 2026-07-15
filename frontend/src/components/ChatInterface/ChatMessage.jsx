import React from 'react'

export default function ChatMessage({ msg }) {
  const isAI = msg.role === 'ai'
  
  // Try to detect if it's a success message (e.g. Interaction logged successfully)
  const isSuccess = isAI && msg.content && (msg.content.includes('Interaction logged successfully') || msg.content.includes('successfully'))
  
  let msgClass = 'user'
  if (isAI) {
    msgClass = isSuccess ? 'success' : 'system'
  }

  return (
    <div className={`chat-msg ${msgClass}`}>
      <div className="chat-bubble">
        {isSuccess && '✅ '}
        {msg.content}
      </div>
      {isAI && msg.tool_used && (
        <div style={{ fontSize: '10px', color: '#9ca3af', marginTop: '4px', paddingLeft: '4px' }}>
          🔧 Tool: {msg.tool_used}
        </div>
      )}
    </div>
  )
}
