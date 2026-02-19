"""
数据库迁移脚本：为 Session 表添加 refresh_token 和 refresh_expires_at 字段
"""
import sqlite3
import os
from pathlib import Path

def migrate_database():
    """执行数据库迁移"""
    # 获取数据库路径
    db_path = Path(__file__).parent.parent.parent / "data" / "auth.db"

    if not db_path.exists():
        print(f"数据库文件不存在: {db_path}")
        print("系统将在首次启动时自动创建包含新字段的数据库")
        return False

    print(f"正在迁移数据库: {db_path}")

    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    try:
        # 检查字段是否已存在
        cursor.execute("PRAGMA table_info(sessions)")
        columns = [col[1] for col in cursor.fetchall()]

        if 'refresh_token' in columns:
            print("字段 refresh_token 已存在，无需迁移")
            conn.close()
            return True

        # 添加新字段
        print("添加 refresh_token 字段...")
        cursor.execute("ALTER TABLE sessions ADD COLUMN refresh_token VARCHAR(500)")

        print("添加 refresh_expires_at 字段...")
        cursor.execute("ALTER TABLE sessions ADD COLUMN refresh_expires_at DATETIME")

        conn.commit()
        print("迁移成功！")
        return True

    except Exception as e:
        conn.rollback()
        print(f"迁移失败: {e}")
        print("建议删除数据库文件让系统重新创建")
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    success = migrate_database()
    exit(0 if success else 1)
