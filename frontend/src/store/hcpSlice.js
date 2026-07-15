import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../services/api'

export const fetchHCPs = createAsyncThunk('hcps/fetchAll', async (search = '') => {
  const res = await api.get('/api/hcps', { params: search ? { search } : {} })
  return res.data
})

export const createHCP = createAsyncThunk('hcps/create', async (data) => {
  const res = await api.post('/api/hcps', data)
  return res.data
})

const hcpSlice = createSlice({
  name: 'hcps',
  initialState: { items: [], loading: false, error: null },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchHCPs.pending,   (s) => { s.loading = true; s.error = null })
      .addCase(fetchHCPs.fulfilled, (s, a) => { s.loading = false; s.items = a.payload })
      .addCase(fetchHCPs.rejected,  (s, a) => { s.loading = false; s.error = a.error.message })
      .addCase(createHCP.fulfilled, (s, a) => { s.items.push(a.payload) })
  },
})

export default hcpSlice.reducer
