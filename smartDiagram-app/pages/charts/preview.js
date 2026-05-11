const chartService = require('../../services/charts')

Page({
  data: {
    chartId: null,
    chart: {},
    svgUrl: '',
    title: '',
    loading: false,
    previewLoading: true,
    exportLoading: false,
    exportFormat: '',
    errorMsg: '',
  },

  onLoad(options) {
    this.setData({ chartId: options.id || null })
    this.loadPreview()
  },

  async loadPreview() {
    if (!this.data.chartId) {
      this.setData({ previewLoading: false, errorMsg: '缺少图表 ID' })
      return
    }
    this.setData({ previewLoading: true, errorMsg: '' })
    try {
      const result = await chartService.getChartPreview(this.data.chartId)
      this.setData({
        chart: result || {},
        svgUrl: (result && result.svgUrl) ? result.svgUrl : '',
        title: (result && result.title) ? result.title : '图表预览',
        previewLoading: false,
      })
    } catch (error) {
      this.setData({
        errorMsg: error.message || '加载预览失败',
        previewLoading: false,
      })
    }
  },

  exportSvg() {
    this.exportByFormat('svg')
  },

  exportPng() {
    this.exportByFormat('png')
  },

  exportVsdx() {
    this.exportByFormat('vsdx')
  },

  async exportByFormat(format) {
    if (!this.data.chartId) return

    this.setData({ exportLoading: true, exportFormat: format })
    try {
      const result = await chartService.exportChart(this.data.chartId, format)
      const downloadUrl = (result && result.downloadUrl) ? result.downloadUrl : ''

      if (!downloadUrl) {
        // Fallback: try using the svgUrl directly
        const fallbackUrl = this.data.svgUrl
        if (!fallbackUrl) {
          wx.showToast({ title: '没有可导出的数据', icon: 'none' })
          return
        }
        await this.downloadByUrl(fallbackUrl, format)
        return
      }

      await this.downloadByUrl(downloadUrl, format)
    } catch (error) {
      wx.showToast({ title: '导出失败: ' + (error.message || '未知错误'), icon: 'none' })
    } finally {
      this.setData({ exportLoading: false, exportFormat: '' })
    }
  },

  async downloadByUrl(url, format) {
    wx.showLoading({ title: `正在导出 ${format.toUpperCase()}...` })

    // data URL → save to album or file
    if (url.startsWith('data:')) {
      if (format === 'png') {
        this.savePngToAlbum(url)
      } else {
        this.saveFile(url, format)
      }
      return
    }

    // Remote URL → download first
    try {
      const res = await this.downloadFile(url)
      wx.hideLoading()

      if (format === 'png') {
        wx.saveImageToPhotosAlbum({
          filePath: res.tempFilePath,
          success: () => wx.showToast({ title: 'PNG 已保存到手机相册', icon: 'success' }),
          fail: () => this.saveFileByPath(res.tempFilePath, format),
        })
      } else {
        wx.saveFile({
          tempFilePath: res.tempFilePath,
          success: (saveRes) => {
            wx.showToast({ title: `已保存 .${format} 文件`, icon: 'success' })
          },
          fail: () => wx.showToast({ title: '保存文件失败', icon: 'none' }),
        })
      }
    } catch (err) {
      wx.hideLoading()
      wx.showToast({ title: '下载失败', icon: 'none' })
    }
  },

  downloadFile(url) {
    return new Promise((resolve, reject) => {
      wx.downloadFile({
        url,
        success: resolve,
        fail: reject,
      })
    })
  },

  savePngToAlbum(dataUrl) {
    const fs = wx.getFileSystemManager()
    const base64 = dataUrl.split(',')[1]
    if (!base64) {
      wx.showToast({ title: '图片数据异常', icon: 'none' })
      return
    }
    const buffer = wx.base64ToArrayBuffer(base64)
    const tempPath = `${wx.env.USER_DATA_PATH}/temp_export_${Date.now()}.png`
    try {
      fs.writeFileSync(tempPath, buffer)
      wx.saveImageToPhotosAlbum({
        filePath: tempPath,
        success: () => wx.showToast({ title: 'PNG 已保存到手机相册', icon: 'success' }),
        fail: () => this.saveFile(dataUrl, 'png'),
      })
    } catch (err) {
      wx.showToast({ title: '导出失败', icon: 'none' })
    }
  },

  saveFile(dataUrl, format) {
    const fs = wx.getFileSystemManager()
    const base64 = dataUrl.split(',')[1]
    if (!base64) {
      wx.showToast({ title: '文件数据异常', icon: 'none' })
      return
    }
    const buffer = wx.base64ToArrayBuffer(base64)
    const extMap = { svg: 'svg', png: 'png', vsdx: 'vsdx' }
    const ext = extMap[format] || format
    const tempPath = `${wx.env.USER_DATA_PATH}/chart_${this.data.chartId}_${Date.now()}.${ext}`

    try {
      fs.writeFileSync(tempPath, buffer)
      wx.saveFile({
        tempFilePath: tempPath,
        success: () => wx.showToast({ title: `已导出为 .${ext} 文件`, icon: 'success' }),
        fail: () => wx.showToast({ title: '保存文件失败', icon: 'none' }),
      })
    } catch (err) {
      wx.showToast({ title: '导出失败', icon: 'none' })
    }
  },

  saveFileByPath(filePath, format) {
    wx.saveFile({
      tempFilePath: filePath,
      success: () => wx.showToast({ title: `已保存 .${format} 文件`, icon: 'success' }),
      fail: () => wx.showToast({ title: '保存文件失败', icon: 'none' }),
    })
  },

  deleteChart() {
    wx.showModal({
      title: '确认删除',
      content: '删除后无法恢复',
      success: async (res) => {
        if (!res.confirm) return
        try {
          await chartService.deleteChart(this.data.chartId)
          wx.showToast({ title: '已删除', icon: 'success' })
          wx.navigateBack()
        } catch (error) {
          wx.showToast({ title: '删除失败', icon: 'none' })
        }
      },
    })
  },

  onShareAppMessage() {
    return {
      title: this.data.title || '绘小智图表',
      path: `/pages/charts/preview?id=${this.data.chartId}`,
    }
  },
})
