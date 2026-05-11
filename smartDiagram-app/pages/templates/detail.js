const templateService = require('../../services/templates')
const chartService = require('../../services/charts')

Page({
  data: {
    templateId: null,
    template: {},
    sourceText: '',
    loading: false,
    loadFailed: false,
    loadFailedMsg: '',
    generating: false,
  },

  onLoad(options) {
    this.setData({ templateId: options.id || null })
    this.loadDetail()
  },

  async loadDetail() {
    if (!this.data.templateId) {
      this.setData({ loading: false, loadFailed: true, loadFailedMsg: '缺少模板 ID' })
      return
    }
    this.setData({ loading: true, loadFailed: false })
    try {
      const template = await templateService.getTemplateDetail(this.data.templateId)
      const sourceText = this.extractSourceText(template)
      this.setData({ template, sourceText, loading: false })
    } catch (error) {
      this.setData({
        loading: false,
        loadFailed: true,
        loadFailedMsg: error.message || '加载失败，请检查网络后重试',
      })
    }
  },

  // Extract raw source input from various data shapes
  extractSourceText(template) {
    if (!template) return ''
    // sourceData might be a JSON string or an object
    let sourceData = template.sourceData
    if (typeof sourceData === 'string') {
      try {
        sourceData = JSON.parse(sourceData)
      } catch {
        return sourceData // plain text, return as-is
      }
    }
    // If it's an object with an "input" field, use that
    if (sourceData && typeof sourceData === 'object') {
      return sourceData.input || ''
    }
    return ''
  },

  async generateMyChart() {
    const template = this.data.template
    if (!template || !template.chartType) {
      wx.showToast({ title: '模板数据异常', icon: 'none' })
      return
    }

    const token = wx.getStorageSync('token')
    if (!token) {
      wx.showModal({
        title: '未登录',
        content: '请先登录',
        success: (res) => {
          if (res.confirm) { wx.switchTab({ url: '/pages/user/index' }) }
        },
      })
      return
    }

    this.setData({ generating: true })
    try {
      const input = this.data.sourceText || template.description || template.name || ''
      let result = null

      if (template.chartType === 'er') {
        result = await chartService.generateEr(input, template.id)
      } else if (template.chartType === 'flow') {
        result = await chartService.generateFlow(input, template.id)
      } else {
        result = await chartService.generateClass(input, template.id)
      }

      if (result && result.id) {
        wx.navigateTo({ url: `/pages/charts/preview?id=${result.id}` })
      } else {
        wx.showToast({ title: '生成失败', icon: 'none' })
      }
    } catch (error) {
      wx.showToast({ title: error.message || '生成失败', icon: 'none' })
    } finally {
      this.setData({ generating: false })
    }
  },

  openInEditor() {
    const template = this.data.template
    if (!template || !template.chartType) return

    const pageMap = { er: 'er-gen', flow: 'flow-gen', class: 'class-gen' }
    const page = pageMap[template.chartType]
    if (!page) return

    const encodedInput = encodeURIComponent(this.data.sourceText || '')
    const url = `/pages/${page}/${page}?input=${encodedInput}&templateId=${template.id}`

    wx.navigateTo({ url })
  },

  onShareAppMessage() {
    const t = this.data.template
    return {
      title: t.name || '绘小智模板',
      path: `/pages/templates/detail?id=${this.data.templateId}`,
    }
  },
})
