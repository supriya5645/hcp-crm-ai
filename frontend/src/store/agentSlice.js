import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../services/api'

export const sendChatMessage = createAsyncThunk('agent/chat', async ({ message, session_id }) => {
  const res = await api.post('/api/agent/chat', { message, session_id })
  return res.data
})

const agentSlice = createSlice({
  name: 'agent',
  initialState: {
    messages: [],
    loading: false,
    sessionId: `session_${Date.now()}`,
    lastToolUsed: null,
    lastToolData: null,
  },
  reducers: {
    addUserMessage: (s, a) => {
      s.messages.push({ role: 'user', content: a.payload, timestamp: new Date().toISOString() })
    },
    clearMessages: (s) => { s.messages = [] },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (s) => { s.loading = true })
      .addCase(sendChatMessage.fulfilled, (s, a) => {
        s.loading = false
        s.messages.push({
          role: 'ai',
          content: a.payload.reply,
          timestamp: new Date().toISOString(),
          tool_used: a.payload.tool_used,
          data: a.payload.data,
        })
        s.lastToolUsed = a.payload.tool_used
        s.lastToolData = a.payload.data
      })
      .addCase(sendChatMessage.rejected, (s, a) => {
        s.loading = false
        s.messages.push({ role: 'ai', content: 'Sorry, I encountered an error. Please try again.', timestamp: new Date().toISOString() })
      })
  },
})

export const { addUserMessage, clearMessages } = agentSlice.actions
export default agentSlice.reducer
