import { defineStore } from 'pinia'
import { authApi } from '@/api'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || '{}')
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    username: (state) => state.user.username || '',
    role: (state) => state.user.role || '',
    roleLabel: (state) => {
      const map = { admin: '管理员', tester: '测试人员', developer: '开发人员' }
      return map[state.user.role] || ''
    }
  },
  actions: {
    async login(credentials) {
      const res = await authApi.login(credentials)
      this.token = res.access_token
      this.user = res.user
      localStorage.setItem('token', res.access_token)
      localStorage.setItem('user', JSON.stringify(res.user))
      return res
    },
    logout() {
      this.token = ''
      this.user = {}
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})
