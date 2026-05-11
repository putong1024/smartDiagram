const templateService = require('../../services/templates')

Page({
  data: {
    keyword: '',
    currentTab: 'all',
    tabs: [
      { key: 'all', label: '全部' },
      { key: 'er', label: 'ER 图' },
      { key: 'flow', label: '流程图' },
      { key: 'class', label: '类图' },
    ],
    templates: [],
    loading: false,
    loadFailed: false,
    page: 1,
    hasMore: true,
    pageSize: 10,
  },

  onLoad() {
    this.loadTemplates(true)
  },

  onPullDownRefresh() {
    this.setData({ page: 1, hasMore: true, templates: [], loadFailed: false })
    this.loadTemplates(true).finally(() => wx.stopPullDownRefresh())
  },

  onReachBottom() {
    if (!this.data.hasMore || this.data.loading || this.data.loadFailed) return
    this.setData({ page: this.data.page + 1 })
    this.loadTemplates(false)
  },

  onInput(event) {
    this.setData({ keyword: event.detail.value })
  },

  onSearch() {
    this.setData({ page: 1, templates: [], hasMore: true, loadFailed: false })
    this.loadTemplates(true)
  },

  clearSearch() {
    this.setData({ keyword: '', currentTab: 'all', page: 1, templates: [], hasMore: true, loadFailed: false })
    this.loadTemplates(true)
  },

  switchTab(event) {
    const key = event.currentTarget.dataset.key
    if (key === this.data.currentTab) return
    this.setData({ currentTab: key, page: 1, templates: [], hasMore: true, loadFailed: false })
    this.loadTemplates(true)
  },

  async loadTemplates(reset) {
    if (!this.data.hasMore && !reset) return
    this.setData({ loading: true })
    try {
      const params = {
        type: this.data.currentTab === 'all' ? '' : this.data.currentTab,
        keyword: this.data.keyword,
        page: this.data.page,
        size: this.data.pageSize,
      }
      const result = await templateService.getTemplates(params)
      const list = result && result.records ? result.records : result || []
      this.setData({
        templates: reset ? list : this.data.templates.concat(list),
        hasMore: list.length >= this.data.pageSize,
        loadFailed: false,
      })
    } catch (error) {
      if (!error.message || !error.message.includes('Login expired')) {
        this.setData({ loadFailed: true, templates: [] })
      }
    } finally {
      this.setData({ loading: false })
    }
  },

  retryLoad() {
    this.setData({ page: 1, templates: [], hasMore: true, loadFailed: false })
    this.loadTemplates(true)
  },

  goToDetail(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/templates/detail?id=${id}` })
  },

  goToHome() {
    wx.switchTab({ url: '/pages/index/index' })
  },

  typeLabel(type) {
    const map = { er: 'ER 图', flow: '流程图', class: '类图' }
    return map[type] || type
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - 模板库',
      path: '/pages/templates/list',
    }
  },
})
