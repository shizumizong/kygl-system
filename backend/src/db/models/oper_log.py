"""操作日志表 log_opers（沿用 vueworkdb_teach 的日志表字段命名）"""
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from db.models.base import Base


class OperLog(Base):
    __tablename__ = "log_opers"
    __table_args__ = {"comment": "操作日志表"}

    oper_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    title: Mapped[Optional[str]] = mapped_column(String(128), comment="操作模块，如：科研项目")
    business_type: Mapped[Optional[int]] = mapped_column(Integer, default=0, comment="0其他 1新增 2修改 3删除 4登录 5上传 6退出")
    method: Mapped[Optional[str]] = mapped_column(String(255), comment="请求方法")
    oper_name: Mapped[Optional[str]] = mapped_column(String(64), comment="操作人")
    oper_url: Mapped[Optional[str]] = mapped_column(String(255), comment="请求URL")
    oper_ip: Mapped[Optional[str]] = mapped_column(String(64), comment="操作IP")
    oper_param: Mapped[Optional[str]] = mapped_column(String(1024), comment="请求参数")
    status: Mapped[Optional[str]] = mapped_column(String(1), default="0", comment="0正常 1异常")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now, comment="操作时间")
