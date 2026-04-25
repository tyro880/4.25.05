import { reactive, readonly } from 'vue'
import { userApi } from '../api'

const state = reactive({
  user: null,
  isLoading: false
})

const getStoredUser = () => {
  try {
    const stored = localStorage.getItem('user')
    if (stored) {
      return JSON.parse(stored)
    }
  } catch (e) {
    console.error('Failed to parse user from localStorage:', e)
  }
  return null
}

const updateLocalStorage = (userData) => {
  if (userData) {
    localStorage.setItem('user', JSON.stringify(userData))
  } else {
    localStorage.removeItem('user')
  }
}

state.user = getStoredUser()

const actions = {
  async fetchUserInfo() {
    state.isLoading = true
    try {
      const res = await userApi.getInfo()
      if (res.data.success) {
        state.user = res.data.data
        updateLocalStorage(res.data.data)
      }
    } catch (error) {
      console.error('Failed to fetch user info:', error)
    } finally {
      state.isLoading = false
    }
  },

  setUser(userData) {
    state.user = userData
    updateLocalStorage(userData)
  },

  updateBalance(newBalance) {
    if (state.user) {
      state.user.balance = newBalance
      updateLocalStorage(state.user)
    }
  },

  updateUser(updates) {
    if (state.user) {
      Object.assign(state.user, updates)
      updateLocalStorage(state.user)
    }
  },

  logout() {
    state.user = null
    updateLocalStorage(null)
  }
}

export const useStore = () => {
  return {
    state: readonly(state),
    ...actions
  }
}

export default { state, ...actions }
