const templateService = require('../../services/templates')
const chartService = require('../../services/charts')

Page({
  data: {
    banners: [
      { id: 1, text: 'SQL 转 ER 图', desc: '粘贴建表语句，自动生成实体关系图' },
      { id: 2, text: '描述转流程图', desc: '用文字描述流程，自动生成流程图' },
      { id: 3, text: '代码转类图', desc: '粘贴 Java 代码，自动生成 UML 类图' },
    ],
    hotTemplates: [],
    loading: false,
    isLoggedIn: false,
    myStats: { er: 0, flow: 0, class: 0 },
  },

  onLoad() {
    this.loadHotTemplates()
  },

  onShow() {
    // Silent refresh when navigating back
    if (this.data.hotTemplates.length === 0) {
      this.loadHotTemplates()
    }
    this.checkLogin()
    if (this.data.isLoggedIn) {
      this.loadMyStats()
    }
  },

  checkLogin() {
    const token = wx.getStorageSync('token')
    this.setData({ isLoggedIn: !!token })
  },

  async loadMyStats() {
    try {
      const result = await chartService.getMyCharts({ page: 1, size: 999 })
      const charts = result && result.records ? result.records : result || []
      this.setData({
        myStats: {
          er: charts.filter(c => c.chartType === 'er').length,
          flow: charts.filter(c => c.chartType === 'flow').length,
          class: charts.filter(c => c.chartType === 'class').length,
        },
      })
    } catch {
      // Silent
    }
  },

  async loadHotTemplates() {
    this.setData({ loading: true })
    try {
      const result = await templateService.getTemplates({ page: 1, size: 6 })
      this.setData({
        hotTemplates: result && result.records ? result.records : result || [],
      })
    } catch (error) {
      console.warn('Failed to load hot templates:', error.message)
    } finally {
      this.setData({ loading: false })
    }
  },

  goToErGen() {
    wx.navigateTo({ url: '/pages/er-gen/er-gen' })
  },

  goToFlowGen() {
    wx.navigateTo({ url: '/pages/flow-gen/flow-gen' })
  },

  goToClassGen() {
    wx.navigateTo({ url: '/pages/class-gen/class-gen' })
  },

  goToTemplateDetail(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/templates/detail?id=${id}` })
  },

  goToTemplates() {
    wx.switchTab({ url: '/pages/templates/list' })
  },

  goToCharts() {
    wx.switchTab({ url: '/pages/charts/list' })
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - 智能图表生成工具',
      path: '/pages/index/index',
    }
  },
})
