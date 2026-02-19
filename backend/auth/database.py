"""
认证数据库连接管理
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path
from .models import Base

# 数据库文件路径
AUTH_DB_PATH = Path(__file__).parent.parent.parent / "data" / "auth.db"
AUTH_DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# 创建数据库引擎
engine = create_engine(
    f"sqlite:///{AUTH_DB_PATH}",
    connect_args={"check_same_thread": False},  # SQLite 特定配置
    echo=False  # 设置为 True 可查看 SQL 日志
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_auth_db():
    """初始化认证数据库"""
    Base.metadata.create_all(bind=engine)

    # 创建默认管理员用户（如果不存在）
    from .crud import create_default_admin
    create_default_admin()


def get_db() -> Session:
    """
    获取数据库会话

    用法:
        @app.get("/api/users")
        async def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
