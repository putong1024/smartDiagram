const DEFAULT_API_BASE_URL = 'http://localhost:8080/api'

function resolveEnvVersion() {
  try {
    if (typeof wx.getAccountInfoSync === 'function') {
      return wx.getAccountInfoSync().miniProgram.envVersion || 'develop'
    }
  } catch (error) {
    return 'develop'
  }

  return 'develop'
}

const ENV_VERSION = resolveEnvVersion()

const API_BASE_URL_MAP = {
  develop: DEFAULT_API_BASE_URL,
  trial: DEFAULT_API_BASE_URL,
  release: DEFAULT_API_BASE_URL,
}

function getApiBaseUrl() {
  return API_BASE_URL_MAP[ENV_VERSION] || DEFAULT_API_BASE_URL
}

module.exports = {
  ENV_VERSION,
  getApiBaseUrl,
}
