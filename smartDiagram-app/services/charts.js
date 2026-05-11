const api = require('../utils/api')

function generateEr(input, templateId) {
  return api.generateEr(input, templateId)
}

function generateFlow(input, templateId) {
  return api.generateFlow(input, templateId)
}

function generateClass(input, templateId) {
  return api.generateClass(input, templateId)
}

function getChartPreview(id) {
  return api.getChartPreview(id)
}

function exportChart(id, format) {
  return api.exportChart(id, format)
}

function getMyCharts(params) {
  return api.getMyCharts(params)
}

function deleteChart(id) {
  return api.deleteChart(id)
}

module.exports = {
  generateEr,
  generateFlow,
  generateClass,
  getChartPreview,
  exportChart,
  getMyCharts,
  deleteChart,
}
