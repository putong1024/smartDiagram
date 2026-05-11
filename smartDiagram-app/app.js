const { getApiBaseUrl } = require('./config/env')

App({
  globalData: {
    token: null,
    userInfo: null,
    apiBaseUrl: getApiBaseUrl(),
  },

  onLaunch() {
    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
    }
  },
})
