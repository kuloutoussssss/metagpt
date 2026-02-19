/**
 * 请求管理器
 * 用于统一处理 API 请求的防抖、节流、缓存等
 */

// 请求队列，用于控制并发请求数量
const requestQueue = []
const MAX_CONCURRENT_REQUESTS = 5
let activeRequests = 0

// 请求缓存（短时间缓存，避免重复请求）
const requestCache = new Map()
const CACHE_TTL = 2000 // 2 秒

// 正在进行的请求（避免重复发送）
const pendingRequests = new Map()

/**
 * 检查是否可以发送请求（频率限制）
 * @param {string} key - 请求的唯一标识
 * @returns {boolean} - 是否可以发送请求
 */
function canMakeRequest(key) {
  // 检查是否有相同的请求正在进行
  if (pendingRequests.has(key)) {
    console.log(`[RequestManager] 请求 ${key} 已在处理中，已跳过`)
    return false
  }

  // 检查缓存
  const cached = requestCache.get(key)
  if (cached) {
    const age = Date.now() - cached.timestamp
    if (age < CACHE_TTL) {
      console.log(`[RequestManager] 请求 ${key} 使用缓存 (剩余 ${CACHE_TTL - age}ms)`)
      return false
    } else {
      requestCache.delete(key)
    }
  }

  // 检查并发数量
  if (activeRequests >= MAX_CONCURRENT_REQUESTS) {
    console.log(`[RequestManager] 并发请求数已达上限 (${MAX_CONCURRENT_REQUESTS})，请求已加入队列`)
    return false
  }

  return true
}

/**
 * 标记请求为进行中
 * @param {string} key - 请求的唯一标识
 * @param {Promise} promise - 请求的 Promise
 */
function markRequestPending(key, promise) {
  pendingRequests.set(key, promise)
}

/**
 * 标记请求为完成
 * @param {string} key - 请求的唯一标识
 */
function markRequestComplete(key) {
  pendingRequests.delete(key)
  activeRequests--

  // 处理队列中的请求
  processQueue()
}

/**
 * 缓存请求结果
 * @param {string} key - 请求的唯一标识
 * @param {any} data - 响应数据
 */
function cacheRequest(key, data) {
  requestCache.set(key, {
    data,
    timestamp: Date.now()
  })

  // 定期清理过期缓存
  if (requestCache.size > 100) {
    const now = Date.now()
    for (const [k, v] of requestCache.entries()) {
      if (now - v.timestamp > CACHE_TTL) {
        requestCache.delete(k)
      }
    }
  }
}

/**
 * 从缓存获取请求结果
 * @param {string} key - 请求的唯一标识
 * @returns {any|null} - 缓存的数据或 null
 */
function getCachedRequest(key) {
  const cached = requestCache.get(key)
  if (cached && Date.now() - cached.timestamp < CACHE_TTL) {
    return cached.data
  }
  return null
}

/**
 * 处理队列中的请求
 */
function processQueue() {
  while (requestQueue.length > 0 && activeRequests < MAX_CONCURRENT_REQUESTS) {
    const { key, fn, resolve, reject } = requestQueue.shift()
    executeRequest(key, fn, resolve, reject)
  }
}

/**
 * 执行请求
 * @param {string} key - 请求的唯一标识
 * @param {Function} fn - 请求函数
 * @param {Function} resolve - Promise resolve
 * @param {Function} reject - Promise reject
 */
async function executeRequest(key, fn, resolve, reject) {
  activeRequests++

  try {
    // 检查是否有相同的请求已完成
    const cached = getCachedRequest(key)
    if (cached) {
      resolve(cached)
      markRequestComplete(key)
      return
    }

    // 执行请求
    const result = await fn()

    // 缓存结果
    cacheRequest(key, result)

    // 检查是否有等待相同请求的 Promise
    const pending = pendingRequests.get(key)
    if (pending) {
      // 通知所有等待的 Promise
      pending.forEach(p => p.resolve(result))
    }

    resolve(result)
  } catch (error) {
    // 检查是否有等待相同请求的 Promise
    const pending = pendingRequests.get(key)
    if (pending) {
      // 通知所有等待的 Promise
      pending.forEach(p => p.reject(error))
    }

    reject(error)
  } finally {
    markRequestComplete(key)
  }
}

/**
 * 发送托管请求
 * @param {string} key - 请求的唯一标识
 * @param {Function} fn - 请求函数
 * @param {Object} options - 选项
 * @returns {Promise} - 请求的 Promise
 */
export function managedRequest(key, fn, options = {}) {
  const {
    skipCache = false,
    priority = 'normal' // normal, high
  } = options

  // 如果跳过缓存或可以发送请求
  if (skipCache || canMakeRequest(key)) {
    return new Promise((resolve, reject) => {
      executeRequest(key, fn, resolve, reject)
    })
  }

  // 如果有相同的请求正在进行，等待它完成
  if (pendingRequests.has(key)) {
    console.log(`[RequestManager] 等待正在进行的请求: ${key}`)
    return new Promise((resolve, reject) => {
      const pending = pendingRequests.get(key)
      pending.push({ resolve, reject })
    })
  }

  // 加入队列
  return new Promise((resolve, reject) => {
    const queueItem = { key, fn, resolve, reject, priority }
    if (priority === 'high') {
      requestQueue.unshift(queueItem)
    } else {
      requestQueue.push(queueItem)
    }
    console.log(`[RequestManager] 请求已加入队列: ${key} (队列长度: ${requestQueue.length})`)
  })
}

/**
 * 清除缓存
 * @param {string} key - 请求的唯一标识（可选，不传则清除所有）
 */
export function clearRequestCache(key) {
  if (key) {
    requestCache.delete(key)
  } else {
    requestCache.clear()
  }
}

/**
 * 获取请求统计信息
 */
export function getRequestStats() {
  return {
    queueLength: requestQueue.length,
    activeRequests,
    pendingRequests: pendingRequests.size,
    cacheSize: requestCache.size
  }
}

const requestManager = {
  get: (url, options = {}) => {
    const key = `GET:${url}`
    return managedRequest(key, () => window.axios.get(url, options), options)
  },
  post: (url, data, options = {}) => {
    const key = `POST:${url}:${JSON.stringify(data)}`
    return managedRequest(key, () => window.axios.post(url, data, options), { ...options, skipCache: true })
  },
  put: (url, data, options = {}) => {
    const key = `PUT:${url}:${JSON.stringify(data)}`
    return managedRequest(key, () => window.axios.put(url, data, options), { ...options, skipCache: true })
  },
  delete: (url, options = {}) => {
    const key = `DELETE:${url}`
    return managedRequest(key, () => window.axios.delete(url, options), { ...options, skipCache: true })
  }
}

export default requestManager
