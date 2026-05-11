const { getApiBaseUrl } = require('../config/env')

function getAuthHeader() {
  const token = wx.getStorageSync('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

function handleUnauthorized() {
  wx.removeStorageSync('token')

  const app = getApp()
  if (app && app.globalData) {
    app.globalData.token = null
    app.globalData.userInfo = null
  }

  wx.showModal({
    title: '登录已过期',
    content: '您的登录状态已失效，请重新登录',
    confirmText: '去登录',
    showCancel: false,
    success(res) {
      if (res.confirm) {
        wx.switchTab({ url: '/pages/user/index' })
      }
    },
  })
}

function request(method, url, data = {}) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: `${getApiBaseUrl()}${url}`,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        ...getAuthHeader(),
      },
      success(res) {
        const result = res.data || {}

        if (result.code === 200) {
          resolve(result.data)
          return
        }

        if (result.code === 401) {
          handleUnauthorized()
          reject(new Error('Login expired'))
          return
        }

        wx.showToast({
          title: result.message || '请求失败',
          icon: 'none',
        })
        reject(new Error(result.message || 'Request failed'))
      },
      fail(err) {
        wx.showToast({
          title: '网络错误',
          icon: 'none',
        })
        reject(err)
      },
    })
  })
}

module.exports = {
  request,
  wxLogin(code) {
    return request('POST', '/wx/login', { code })
  },
  generateEr(input, templateId) {
    return request('POST', '/chart/generate/er', { input, templateId })
  },
  generateFlow(input, templateId) {
    return request('POST', '/chart/generate/flow', { input, templateId })
  },
  generateClass(input, templateId) {
    return request('POST', '/chart/generate/class', { input, templateId })
  },
  getChartPreview(id) {
    return request('GET', `/chart/${id}/preview`)
  },
  exportChart(id, format) {
    return request('GET', `/chart/${id}/export/${format}`)
  },
  getMyCharts(params) {
    return request('GET', '/chart/my', params)
  },
  deleteChart(id) {
    return request('DELETE', `/chart/${id}`)
  },
  getTemplates(params) {
    return request('GET', '/template/list', params)
  },
  getTemplateDetail(id) {
    return request('GET', `/template/${id}`)
  },
}
