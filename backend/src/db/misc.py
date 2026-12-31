"""数据库初始化工具（对应 flask-teach 的 db/misc.py）。"""
from logging import getLogger

from db.models.base import Base

logger = getLogger(__name__)


def initialize_database(engine):
    """按 ORM 模型创建尚不存在的表（表结构以 sql/schema.sql 为准）。"""
    import db.models  # noqa: F401  导入全部模型，注册到 Base.metadata

    logger.info("正在初始化数据库...")
    Base.metadata.create_all(engine)
    logger.info("数据库初始化完成.")
