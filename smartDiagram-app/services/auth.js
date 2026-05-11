const api = require('../utils/api')

function wxLogin(code) {
  return api.wxLogin(code)
}

module.exports = {
  wxLogin,
}
