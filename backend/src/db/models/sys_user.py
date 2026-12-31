"""系统用户表 sys_users（字段沿用 vueworkdb_teach 的命名风格，去除 role_ids 冗余列，改为中间表）"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.models.base import Base


class SysUser(Base):
    __tablename__ = "sys_users"
    __table_args__ = {"comment": "系统用户表"}

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    nick_name: Mapped[Optional[str]] = mapped_column(String(128))
    dept_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("sys_depts.dept_id"))
    email: Mapped[Optional[str]] = mapped_column(String(128))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(1), default="0", comment="0正常 1停用")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now)
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    dept: Mapped[Optional["SysDept"]] = relationship(back_populates="users", lazy="joined")  # noqa: F821
    roles: Mapped[List["SysRole"]] = relationship(  # noqa: F821
        secondary="sys_user_roles", back_populates="users", lazy="selectin"
    )
