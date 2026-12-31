"""数据库连接管理（对应 flask-teach 的 db/__init__.py）。"""
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from config import config

engine = create_engine(
    config.mysql.url,
    echo=False,
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    pool_recycle=1800,
)

__all__ = ["engine", "Session"]
