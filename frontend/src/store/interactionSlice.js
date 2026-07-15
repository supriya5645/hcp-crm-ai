import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../services/api'

export const fetchInteractions = createAsyncThunk('interactions/fetchAll', async () => {
  const res = await api.get('/api/interactions')
  return res.data
})

export const createInteraction = createAsyncThunk('interactions/create', async (data) => {
  const res = await api.post('/api/interactions', data)
  return res.data
})

export const updateInteraction = createAsyncThunk('interactions/update', async ({ id, data }) => {
  const res = await api.put(`/api/interactions/${id}`, data)
  return res.data
})

export const deleteInteraction = createAsyncThunk('interactions/delete', async (id) => {
  await api.delete(`/api/interactions/${id}`)
  return id
})

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: { items: [], loading: false, error: null, selectedId: null },
  reducers: {
    setSelected: (s, a) => { s.selectedId = a.payload },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending,   (s) => { s.loading = true })
      .addCase(fetchInteractions.fulfilled, (s, a) => { s.loading = false; s.items = a.payload })
      .addCase(fetchInteractions.rejected,  (s, a) => { s.loading = false; s.error = a.error.message })
      .addCase(createInteraction.fulfilled, (s, a) => { s.items.unshift(a.payload) })
      .addCase(updateInteraction.fulfilled, (s, a) => {
        const idx = s.items.findIndex(i => i.id === a.payload.id)
        if (idx !== -1) s.items[idx] = a.payload
      })
      .addCase(deleteInteraction.fulfilled, (s, a) => {
        s.items = s.items.filter(i => i.id !== a.payload)
      })
  },
})

export const { setSelected } = interactionSlice.actions
export default interactionSlice.reducer
