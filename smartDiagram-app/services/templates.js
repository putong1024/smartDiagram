const api = require('../utils/api')

function getTemplates(params) {
  return api.getTemplates(params)
}

function getTemplateDetail(id) {
  return api.getTemplateDetail(id)
}

module.exports = {
  getTemplates,
  getTemplateDetail,
}
