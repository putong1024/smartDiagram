const chartService = require('../../services/charts')

Page({
  data: {
    input: '',
    loading: false,
    templateId: null,
    exampleText: `开始 -> 用户登录 -> 验证身份 -> {是否通过?} -> [是] 进入首页 -> 结束 / [否] 显示错误 -> 重试 -> 用户登录`,
  },

  onLoad(options) {
    if (options.input) {
      this.setData({ input: decodeURIComponent(options.input) })
    }
    if (options.templateId) {
      this.setData({ templateId: parseInt(options.templateId, 10) })
    }
  },

  onInput(event) {
    this.setData({ input: event.detail.value })
  },

  insertExample() {
    this.setData({ input: this.data.exampleText })
  },

  async generate() {
    const input = this.data.input.trim()
    if (!input) {
      wx.showToast({ title: '请输入流程描述', icon: 'none' })
      return
    }

    const token = wx.getStorageSync('token')
    if (!token) {
      wx.showModal({
        title: '未登录',
        content: '请先登录后再生成图表',
        success: (res) => {
          if (res.confirm) { wx.switchTab({ url: '/pages/user/index' }) }
        },
      })
      return
    }

    this.setData({ loading: true })
    try {
      const result = await chartService.generateFlow(input, this.data.templateId)
      if (result && result.id) {
        wx.navigateTo({ url: `/pages/charts/preview?id=${result.id}` })
      } else {
        wx.showToast({ title: '生成失败，请重试', icon: 'none' })
      }
    } catch (error) {
      wx.showToast({ title: error.message || '生成失败', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - 文本转流程图',
      path: '/pages/flow-gen/flow-gen',
    }
  },
})
