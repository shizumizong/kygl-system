"""系统部门表 sys_depts"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.models.base import Base


class SysDept(Base):
    __tablename__ = "sys_depts"
    __table_args__ = {"comment": "系统部门表"}

    dept_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    dept_name: Mapped[str] = mapped_column(String(128), nullable=False)
    leader: Mapped[Optional[str]] = mapped_column(String(64))
    sort: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    status: Mapped[Optional[str]] = mapped_column(String(1), default="0")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now)

    users: Mapped[List["SysUser"]] = relationship(back_populates="dept")  # noqa: F821
