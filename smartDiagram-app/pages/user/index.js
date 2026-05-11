const app = getApp()
const authService = require('../../services/auth')
const chartService = require('../../services/charts')

Page({
  data: {
    userInfo: {},
    isLoggedIn: false,
    chartCount: 0,
    displayName: '未登录',
    avatarUrl: '',
    erCount: 0,
    flowCount: 0,
    classCount: 0,
  },

  async onShow() {
    const token = wx.getStorageSync('token')
    const userInfo = app.globalData.userInfo || {}
    this.setData({
      isLoggedIn: !!token,
      userInfo,
      displayName: userInfo.nickname || userInfo.nickName || '未登录',
      avatarUrl: userInfo.avatarUrl || '',
    })

    if (token) {
      this.loadStats()
    }
  },

  async loadStats() {
    try {
      const result = await chartService.getMyCharts({ page: 1, size: 999 })
      const charts = result && result.records ? result.records : result || []
      this.setData({
        chartCount: charts.length || Number(result.total || 0),
        erCount: charts.filter(c => c.chartType === 'er').length,
        flowCount: charts.filter(c => c.chartType === 'flow').length,
        classCount: charts.filter(c => c.chartType === 'class').length,
      })
    } catch (error) {
      // Stats are optional — don't show error
    }
  },

  wxLogin() {
    wx.login({
      success: async (res) => {
        if (!res.code) {
          wx.showToast({ title: '登录失败', icon: 'none' })
          return
        }

        try {
          const result = await authService.wxLogin(res.code)
          if (result && result.token) {
            wx.setStorageSync('token', result.token)
            app.globalData.token = result.token
            app.globalData.userInfo = result.userInfo || null
            wx.showToast({ title: '登录成功', icon: 'success' })
            this.onShow()
          } else {
            wx.showToast({ title: '登录失败，服务器返回异常', icon: 'none' })
          }
        } catch (error) {
          const msg = (error.message || '').toLowerCase()
          if (msg.includes('timeout') || msg.includes('network')) {
            wx.showToast({ title: '网络异常，请检查网络后重试', icon: 'none' })
          } else {
            wx.showToast({ title: error.message || '登录失败', icon: 'none' })
          }
        }
      },
      fail: () => {
        wx.showToast({ title: '微信登录失败，请重试', icon: 'none' })
      },
    })
  },

  logout() {
    wx.showModal({
      title: '确认退出',
      content: '退出登录后需要重新登录',
      success: (res) => {
        if (!res.confirm) {
          return
        }
        wx.removeStorageSync('token')
        app.globalData.token = null
        app.globalData.userInfo = null
        this.setData({
          isLoggedIn: false,
          userInfo: {},
          displayName: '未登录',
          avatarUrl: '',
          chartCount: 0,
          erCount: 0,
          flowCount: 0,
          classCount: 0,
        })
        wx.showToast({ title: '已退出', icon: 'success' })
      },
    })
  },

  goToCharts() {
    wx.switchTab({ url: '/pages/charts/list' })
  },

  goToTemplates() {
    wx.switchTab({ url: '/pages/templates/list' })
  },

  goToHome() {
    wx.switchTab({ url: '/pages/index/index' })
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - 图表生成工具',
      path: '/pages/user/index',
    }
  },
})
