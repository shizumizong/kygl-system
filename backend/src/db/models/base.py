"""数据库模型基类（与 flask-teach 的 Base / to_dict 约定保持一致）。"""
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """所有 ORM 模型的基类"""

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.strftime("%Y-%m-%d %H:%M:%S")
            elif isinstance(value, date):
                value = value.strftime("%Y-%m-%d")
            elif isinstance(value, Decimal):
                value = float(value)
            result[column.name] = value
        return result

    def update_from_dict(self, data: Dict[str, Any]) -> None:
        """从字典更新模型实例（与模板 Base.update_from_dict 一致）"""
        for key, value in data.items():
            if hasattr(self, key) and value is not None:
                setattr(self, key, value)
