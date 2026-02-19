/**
 * 缓存工具
 * 用于优化 API 请求和本地数据缓存
 */

class Cache {
  constructor(ttl = 5 * 60 * 1000) {
    // 默认 TTL 5 分钟
    this.cache = new Map();
    this.ttl = ttl;
  }

  set(key, value, customTTL = null) {
    const ttl = customTTL || this.ttl;
    const expiry = Date.now() + ttl;
    this.cache.set(key, { value, expiry });
  }

  get(key) {
    const item = this.cache.get(key);
    if (!item) return null;

    if (Date.now() > item.expiry) {
      this.cache.delete(key);
      return null;
    }

    return item.value;
  }

  has(key) {
    return this.get(key) !== null;
  }

  delete(key) {
    this.cache.delete(key);
  }

  clear() {
    this.cache.clear();
  }

  // 清理过期缓存
  cleanup() {
    const now = Date.now();
    for (const [key, item] of this.cache.entries()) {
      if (now > item.expiry) {
        this.cache.delete(key);
      }
    }
  }

  // 获取缓存统计
  getStats() {
    return {
      size: this.cache.size,
      keys: Array.from(this.cache.keys())
    };
  }
}

// 导出单例实例
export const apiCache = new Cache(5 * 60 * 1000); // API 缓存 5 分钟
export const shortCache = new Cache(1 * 60 * 1000); // 短期缓存 1 分钟
export const longCache = new Cache(30 * 60 * 1000); // 长期缓存 30 分钟

// 导出类
export default Cache;
