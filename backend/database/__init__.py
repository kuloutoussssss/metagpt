"""
数据库模块
使用 SQLite 进行数据持久化
"""
from .database import Database, get_db

# 使用单例模式的数据库实例
db = get_db()

__all__ = ['Database', 'db', 'get_db']
