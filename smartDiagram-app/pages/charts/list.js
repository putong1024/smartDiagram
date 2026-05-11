const chartService = require('../../services/charts')

Page({
  data: {
    currentTab: 'all',
    tabs: [
      { key: 'all', label: '全部' },
      { key: 'er', label: 'ER 图' },
      { key: 'flow', label: '流程图' },
      { key: 'class', label: '类图' },
    ],
    charts: [],
    loading: false,
    loadFailed: false,
    page: 1,
    hasMore: true,
    pageSize: 20,
  },

  onLoad() {
    this._hasLoaded = false
    this.setData({ loadFailed: false })
    this.loadCharts(true)
  },

  onShow() {
    // Refresh silently when returning from other pages (e.g. after delete)
    if (this._hasLoaded) {
      this.setData({ page: 1, hasMore: true, charts: [], loadFailed: false })
      this.loadCharts(true)
    }
    this._hasLoaded = true
  },

  onPullDownRefresh() {
    this.setData({ page: 1, hasMore: true, charts: [], loadFailed: false })
    this.loadCharts(true).finally(() => wx.stopPullDownRefresh())
  },

  onReachBottom() {
    if (!this.data.hasMore || this.data.loading || this.data.loadFailed) return
    this.setData({ page: this.data.page + 1 })
    this.loadCharts(false)
  },

  switchTab(event) {
    const key = event.currentTarget.dataset.key
    if (key === this.data.currentTab) return
    this.setData({ currentTab: key, page: 1, charts: [], hasMore: true, loadFailed: false })
    this.loadCharts(true)
  },

  async loadCharts(reset) {
    if (!this.data.hasMore && !reset) return
    this.setData({ loading: true })
    try {
      const type = this.data.currentTab === 'all' ? '' : this.data.currentTab
      const result = await chartService.getMyCharts({
        type,
        page: this.data.page,
        size: this.data.pageSize,
      })
      const list = result && result.records ? result.records : result || []
      this.setData({
        charts: reset ? list : this.data.charts.concat(list),
        hasMore: list.length >= this.data.pageSize,
        loadFailed: false,
      })
    } catch (error) {
      // 401 is handled globally by api.js with a login modal — don't double-toast
      if (!error.message || !error.message.includes('Login expired')) {
        this.setData({ loadFailed: true, charts: [] })
      }
    } finally {
      this.setData({ loading: false })
    }
  },

  retryLoad() {
    this.setData({ page: 1, charts: [], hasMore: true, loadFailed: false })
    this.loadCharts(true)
  },

  goToPreview(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/charts/preview?id=${id}` })
  },

  deleteChart(event) {
    const id = event.currentTarget.dataset.id
    wx.showModal({
      title: '确认删除',
      content: '删除后无法恢复',
      success: async (res) => {
        if (!res.confirm) return
        try {
          await chartService.deleteChart(id)
          this.setData({
            charts: this.data.charts.filter((item) => item.id !== id),
          })
          wx.showToast({ title: '已删除', icon: 'success' })
        } catch (error) {
          wx.showToast({ title: '删除失败', icon: 'none' })
        }
      },
    })
  },

  goToHome() {
    wx.switchTab({ url: '/pages/index/index' })
  },

  thumbBg(type) {
    const colors = { er: 'linear-gradient(135deg, #409eff, #337ecc)', flow: 'linear-gradient(135deg, #67c23a, #529b2e)', class: 'linear-gradient(135deg, #e6a23c, #cf9236)' }
    return colors[type] || '#f0f0f0'
  },

  formatTime(time) {
    if (!time) return ''
    return time.substring(0, 16).replace('T', ' ')
  },

  typeLabel(type) {
    const map = { er: 'ER 图', flow: '流程图', class: '类图' }
    return map[type] || type
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - 我的图表',
      path: '/pages/charts/list',
    }
  },
})
