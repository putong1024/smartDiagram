const chartService = require('../../services/charts')

Page({
  data: {
    sqlInput: '',
    loading: false,
    templateId: null,
    exampleSql: `CREATE TABLE \`user\` (
  \`id\` BIGINT NOT NULL AUTO_INCREMENT,
  \`name\` VARCHAR(64) NOT NULL,
  \`email\` VARCHAR(128) DEFAULT NULL,
  \`status\` TINYINT DEFAULT 1,
  PRIMARY KEY (\`id\`)
);

CREATE TABLE \`order\` (
  \`id\` BIGINT NOT NULL AUTO_INCREMENT,
  \`user_id\` BIGINT NOT NULL,
  \`amount\` DECIMAL(10,2) NOT NULL,
  \`status\` TINYINT DEFAULT 0,
  PRIMARY KEY (\`id\`)
);`,
  },

  onLoad(options) {
    // Accept input and templateId from template detail navigation
    if (options.input) {
      this.setData({ sqlInput: decodeURIComponent(options.input) })
    }
    if (options.templateId) {
      this.setData({ templateId: parseInt(options.templateId, 10) })
    }
  },

  onInput(event) {
    this.setData({ sqlInput: event.detail.value })
  },

  insertExample() {
    this.setData({ sqlInput: this.data.exampleSql })
  },

  async generate() {
    const input = this.data.sqlInput.trim()
    if (!input) {
      wx.showToast({ title: '请输入 SQL 建表语句', icon: 'none' })
      return
    }

    // Check login
    const token = wx.getStorageSync('token')
    if (!token) {
      wx.showModal({
        title: '未登录',
        content: '请先登录后再生成图表',
        success: (res) => {
          if (res.confirm) {
            wx.switchTab({ url: '/pages/user/index' })
          }
        },
      })
      return
    }

    this.setData({ loading: true })
    try {
      const result = await chartService.generateEr(input, this.data.templateId)
      if (result && result.id) {
        wx.navigateTo({ url: `/pages/charts/preview?id=${result.id}` })
      } else {
        wx.showToast({ title: '生成失败，请重试', icon: 'none' })
      }
    } catch (error) {
      const msg = error.message || ''
      if (msg.includes('401') || msg.includes('Login')) {
        wx.switchTab({ url: '/pages/user/index' })
      } else {
        wx.showToast({ title: msg || '生成失败', icon: 'none' })
      }
    } finally {
      this.setData({ loading: false })
    }
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - SQL 转 ER 图',
      path: '/pages/er-gen/er-gen',
    }
  },
})
